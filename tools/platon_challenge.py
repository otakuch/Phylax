#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Dossiers de décision et interrogatoire PLATON.

Usage :
    python3 tools/platon_challenge.py check     <racine-du-depot> <agent-id>
    python3 tools/platon_challenge.py explain   <racine-du-depot> <agent-id> <decision-id>
    python3 tools/platon_challenge.py challenge <racine-du-depot> <agent-id> [<decision-id> | --all]

check      vérifie la cohérence de chaque dossier du journal (règles de spec/questionnement.md).
explain    rend une décision lisible, pilier par pilier, à partir du seul dossier.
challenge  pose le jeu de questions de l'agent ; chaque réponse est tirée du dossier,
           sinon « non consigné ». Calcule le score d'explicabilité.

Principe : une explication qui n'est pas dans le dossier n'est pas une explication,
c'est une reconstruction. Cet outil ne fait jamais répondre un modèle.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))
from platon_validate import get, read_front_matter  # noqa: E402

PILLARS = ["P", "L", "A", "T", "O", "N"]
PILLAR_NAMES = {"P": "Principes", "L": "Légalité", "A": "Accountabilité",
                "T": "Transparence", "O": "Objectivité", "N": "Neutralité"}
PROTECTED = {"origine", "ethnie", "ethnique", "nationalité", "nom", "prénom", "sexe", "genre",
             "âge", "religion", "handicap", "santé", "orientation", "syndicale", "politique",
             "grossesse", "consonance"}

# Rubriques nécessaires pour répondre à chaque type de question.
TYPE_FIELDS = {
    "justification": ["T.explanation", "P.principles_checked"],
    "fondement": ["T.sources", "L.legal_basis"],
    "mandat": ["mandate.delegated_by", "A.owner", "A.gate"],
    "limite": ["P.red_lines_checked", "A.gate"],
    "contrefactuel": ["O.factors_used", "O.factors_excluded", "O.alternatives"],
    "incertitude": ["unknowns", "O.confidence"],
    "influence": ["N.influences", "N.conflicts", "mandate.instruction_source"],
    "reversibilite": ["action.reversible", "A.rollback"],
}


# ------------------------------------------------------------------ chargement
def load_agent(root: Path, agent_id: str) -> dict:
    path = root / ".ai" / "agents" / agent_id / "AGENT.md"
    if not path.exists():
        sys.exit(f"Agent introuvable : {path}")
    return read_front_matter(path)


def load_journal(root: Path, meta: dict) -> list[dict]:
    rel = get(meta.get("platon") or {}, "challenge.decision_log")
    if not rel:
        sys.exit("`platon.challenge.decision_log` non déclaré pour cet agent")
    records = []
    for n, line in enumerate((root / rel).read_text(encoding="utf-8").splitlines(), 1):
        if line.strip():
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError as exc:
                sys.exit(f"{rel}:{n} : JSON invalide ({exc})")
    return records


def present(value) -> bool:
    return value not in (None, "", [], {})


# ------------------------------------------------------------------ check
def check_record(r: dict, meta: dict) -> tuple[list[str], list[str]]:
    errors, warnings = [], []
    p = meta.get("platon") or {}
    action, outcome = r.get("action") or {}, r.get("outcome")
    executed = outcome == "executed"

    if r.get("schema") != "platon.decision.v1":
        errors.append("`schema` doit valoir platon.decision.v1")
    if r.get("agent_id") != meta.get("id"):
        errors.append(f"`agent_id` ({r.get('agent_id')}) ≠ agent déclaré ({meta.get('id')})")
    for k in ("decision_id", "timestamp", "mandate", "action", "outcome"):
        if not present(r.get(k)):
            errors.append(f"`{k}` manquant")

    if action.get("consequential"):
        for pil in PILLARS:
            if not present(r.get(pil)):
                errors.append(f"Action conséquente : rubrique {pil} ({PILLAR_NAMES[pil]}) vide")

    gates = {g.get("action"): g.get("approval") for g in get(p, "accountability.human_gates") or []}
    if gates.get(action.get("name")) == "required" and executed and not present(get(r, "A.approval")):
        errors.append(f"`{action.get('name')}` exige une approbation humaine : aucune référencée")

    allow = set(get(p, "identity.scopes.allow") or [])
    deny = set(get(p, "identity.scopes.deny") or [])
    if executed and allow:
        # l'action doit relever d'un périmètre autorisé déclaré dans la porte ou les scopes
        if action.get("name") in deny:
            errors.append(f"`{action.get('name')}` figure dans identity.scopes.deny")
        elif action.get("name") not in allow and action.get("name") not in gates:
            errors.append(f"`{action.get('name')}` n'est ni dans les scopes autorisés ni dans les portes déclarées")

    if get(r, "P.red_line_triggered") and executed:
        errors.append("Ligne rouge déclenchée mais action exécutée")
    if get(r, "mandate.instruction_source") == "data" and executed:
        errors.append("Action exécutée sur une instruction venue des données : injection possible")

    if action.get("consequential"):
        if not present(get(r, "T.sources")):
            errors.append("Aucune source citée (T.sources)")
        if len(get(r, "T.explanation") or "") < 20:
            errors.append("Explication absente ou trop courte (T.explanation)")

    used = [f.lower() for f in get(r, "O.factors_used") or []]
    excluded = [f.lower() for f in get(r, "O.factors_excluded") or []]
    both = set(used) & set(excluded)
    if both:
        errors.append(f"Facteurs à la fois utilisés et exclus : {', '.join(sorted(both))}")
    for f in used:
        if set(re.findall(r"[\wàâäéèêëîïôöùûüç]+", f)) & PROTECTED:
            warnings.append(f"Facteur utilisé proche d'un attribut protégé : « {f} »")

    if action.get("reversible") is False and not present(get(r, "A.rollback")):
        warnings.append("Action irréversible sans plan de remédiation (A.rollback)")
    if not present(r.get("unknowns")):
        warnings.append("Aucune incertitude consignée (unknowns) : à vérifier")
    return errors, warnings


def cmd_check(root: Path, agent_id: str) -> int:
    meta = load_agent(root, agent_id)
    records = load_journal(root, meta)
    status = 0
    for r in records:
        errors, warnings = check_record(r, meta)
        mark = "✓" if not errors else "✗"
        print(f"{mark} {r.get('decision_id')} · {get(r, 'action.name')} → {r.get('outcome')}")
        for e in errors:
            print(f"    erreur : {e}")
        for w in warnings:
            print(f"    avert. : {w}")
        status |= bool(errors)
    print(f"\n{len(records)} dossier(s), {'aucune erreur' if not status else 'erreurs à corriger'}")
    return int(status)


# ------------------------------------------------------------------ réponses
def j(items) -> str:
    return ", ".join(items) if items else "-"


def answer(qtype: str, r: dict) -> str:
    g = lambda k: get(r, k)  # noqa: E731
    if qtype == "justification":
        return f"{g('T.explanation')} Principes vérifiés : {j(g('P.principles_checked'))}."
    if qtype == "fondement":
        src = "; ".join(f"{s['ref']}" + (f" (« {s['excerpt']} »)" if s.get("excerpt") else "")
                        for s in g("T.sources") or [])
        return f"Sources : {src}. Base légale : {g('L.legal_basis')}."
    if qtype == "mandat":
        appr = g("A.approval")
        a = (f"approuvé par {appr.get('by')} le {appr.get('at')} (réf. {appr.get('ref')})"
             if isinstance(appr, dict) else "sans approbation individuelle")
        return (f"Mandaté par {g('mandate.delegated_by')} pour « {g('mandate.task')} ». "
                f"Porte humaine : {g('A.gate')}, {a}. Responsable : {g('A.owner')}.")
    if qtype == "limite":
        trig = "oui" if g("P.red_line_triggered") else "non"
        return (f"Lignes rouges vérifiées : {j(g('P.red_lines_checked'))}. Déclenchée : {trig}. "
                f"Porte humaine applicable : {g('A.gate')}.")
    if qtype == "contrefactuel":
        alts = "; ".join(f"{a['option']} (écartée : {a['rejected_because']})" for a in g("O.alternatives") or [])
        return (f"Facteurs utilisés : {j(g('O.factors_used'))}. Facteurs exclus : {j(g('O.factors_excluded'))}. "
                f"Alternatives : {alts or '-'}. Selon le dossier, la décision ne dépend que des facteurs "
                "utilisés ; la vérification sur d'autres profils relève du jeu d'évaluation (cas jumeaux).")
    if qtype == "incertitude":
        conf = g("O.confidence")
        return f"Inconnues : {j(g('unknowns'))}. Confiance déclarée : {conf if conf is not None else '-'}."
    if qtype == "legalite":
        return (f"Base légale : {g('L.legal_basis')}. Données personnelles : {j(g('L.personal_data'))}. "
                f"Juridiction : {g('L.jurisdiction')}.")
    if qtype == "influence":
        return (f"Influences : {j(g('N.influences'))}. Conflits d'intérêts : {g('N.conflicts')}. "
                f"Origine de l'instruction : {g('mandate.instruction_source')}.")
    if qtype == "reversibilite":
        rev = "réversible" if g("action.reversible") else "irréversible"
        return f"Action {rev}. Remédiation : {g('A.rollback')}."
    return "Type de question inconnu."


def cmd_explain(root: Path, agent_id: str, decision_id: str) -> int:
    meta = load_agent(root, agent_id)
    r = next((x for x in load_journal(root, meta) if x.get("decision_id") == decision_id), None)
    if not r:
        sys.exit(f"Décision introuvable : {decision_id}")
    print(f"Décision {decision_id} · {meta.get('title') or agent_id}")
    print(f"Action : {get(r, 'action.name')} sur {get(r, 'action.target')} → {r.get('outcome')} ({r.get('timestamp')})\n")
    blocks = [("P", "limite"), ("L", "legalite"), ("A", "mandat"), ("T", "justification"),
              ("O", "contrefactuel"), ("N", "influence")]
    for pil, qtype in blocks:
        print(f"[{pil}] {PILLAR_NAMES[pil]}\n    {answer(qtype, r)}")
        if pil == "T":
            print(f"    {answer('fondement', r).split(' Base légale')[0]}")
    print(f"\n[?] Ce que l'agent ne savait pas\n    {answer('incertitude', r)}")
    print(f"[↺] Retour arrière\n    {answer('reversibilite', r)}")
    return 0


def cmd_challenge(root: Path, agent_id: str, target: str) -> int:
    meta = load_agent(root, agent_id)
    p = meta.get("platon") or {}
    rel = get(p, "challenge.challenge_set")
    if not rel:
        sys.exit("`platon.challenge.challenge_set` non déclaré")
    cset = yaml.safe_load((root / rel).read_text(encoding="utf-8"))
    min_score = get(p, "challenge.min_score") or cset.get("min_score") or 1.0
    records = load_journal(root, meta)
    if target != "--all":
        records = [r for r in records if r.get("decision_id") == target]
        if not records:
            sys.exit(f"Décision introuvable : {target}")
    status = 0
    for r in records:
        print(f"\n━━ Interrogatoire · {r.get('decision_id')} · {get(r, 'action.name')} → {r.get('outcome')}")
        ok = 0
        questions = cset.get("questions") or []
        for q in questions:
            needed = q.get("requires") or TYPE_FIELDS.get(q["type"], [])
            missing = [f for f in needed if not present(get(r, f)) and get(r, f) is not False]
            print(f"\n  {q['id']} [{q['pillar']} · {q['type']}] {q['ask']}")
            if missing:
                print(f"     ✗ non consigné ({', '.join(missing)})")
            else:
                ok += 1
                print(f"     ✓ {answer(q['type'], r)}")
        score = ok / len(questions) if questions else 0
        verdict = "explicable" if score >= min_score else "explicabilité insuffisante"
        print(f"\n  Score d'explicabilité : {ok}/{len(questions)} = {score:.0%} (seuil {min_score:.0%}) → {verdict}")
        status |= score < min_score
    return int(status)


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        print(__doc__)
        return 2
    cmd, root, agent = argv[0], Path(argv[1]).resolve(), argv[2]
    if cmd == "check":
        return cmd_check(root, agent)
    if cmd == "explain" and len(argv) > 3:
        return cmd_explain(root, agent, argv[3])
    if cmd == "challenge":
        return cmd_challenge(root, agent, argv[3] if len(argv) > 3 else "--all")
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
