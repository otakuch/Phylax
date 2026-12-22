# SPDX-License-Identifier: Apache-2.0
"""Commande `phylax`."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .decisions import (STATUS_LABELS, cmd_challenge, cmd_check, cmd_explain, journal_path, load_journal,
                        load_verifications, read_journal)
from .journal import confirm, gate, statuses, verify_chain
from .scaffold import init, install_skills
from .validation import PhylaxError, agent_ids, fiche, get, load_agent, validate


def _agents(root: Path, wanted: str | None) -> list[str]:
    ids = [wanted] if wanted else agent_ids(root)
    if not ids:
        raise PhylaxError(f"Aucun agent sous {root / '.ai' / 'agents'}. Pour en créer un : phylax init mon-agent")
    return ids


def _one(root: Path, wanted: str | None) -> str:
    ids = _agents(root, wanted)
    if len(ids) > 1:
        raise PhylaxError(f"Plusieurs agents, précisez lequel avec --agent : {', '.join(ids)}")
    return ids[0]


def run_validate(root: Path, agent: str | None, write: bool, strict: bool = False, as_json: bool = False) -> int:
    status, results = 0, []
    for aid in _agents(root, agent):
        try:
            meta = load_agent(root, aid)
            errors, warnings, info = validate(meta, root)
            if meta.get("id") != aid:
                errors.append(f"`id` ({meta.get('id')}) différent du nom du dossier ({aid})")
        except PhylaxError as exc:
            meta, errors, warnings, info = {}, [str(exc)], [], {}
        failed = bool(errors or (strict and warnings))
        status |= failed
        results.append({"agent": aid, "level": info.get("level"), "ok": not failed,
                        "errors": errors, "warnings": warnings})
        if not as_json:
            print(f"{'✗' if failed else '✓'} {aid} (niveau {info.get('level', '?')}) : "
                  f"{len(errors)} erreur(s), {len(warnings)} avertissement(s)")
            for e in errors:
                print(f"    erreur : {e}")
            for w in warnings:
                print(f"    avert. : {w}")
        if write and meta:
            (root / ".ai/agents" / aid / "FICHE-PLATON.md").write_text(
                fiche(meta, errors, warnings, info), encoding="utf-8", newline="\n")
    if as_json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    return int(status)


def run_verify(root: Path, aid: str) -> int:
    records = read_journal(journal_path(root, load_agent(root, aid)))
    errors = verify_chain(records)
    for e in errors:
        print(f"    erreur : {e}")
    if errors:
        print(f"✗ {aid} : journal altéré")
        return 1
    head = records[-1]["chain"]["hash"] if records else "journal vide"
    print(f"✓ {aid} : {len(records)} ligne(s), chaîne intacte. Dernière empreinte : {head}")
    return 0


def run_followup(root: Path, aid: str) -> int:
    """Chaque action exécutée a-t-elle été vérifiée, et chaque écart traité ?"""
    meta = load_agent(root, aid)
    required = get(meta, "platon.runtime.verification_loop.after_action") == "required"
    checks = load_verifications(root, meta)
    last, status = statuses(checks), 0
    executed = [r["decision_id"] for r in load_journal(root, meta) if r.get("outcome") == "executed"]
    for d in executed:
        state = last.get(d)
        if state in ("confirmed", "resolved"):
            print(f"✓ {d} : {STATUS_LABELS[state].lower()}")
        else:
            bad = required or state == "mismatch"
            print(f"{'✗' if bad else '·'} {d} : {STATUS_LABELS[state].lower() if state else 'aucune vérification consignée'}")
            status |= bad
    dropped = sum(c["status"] == "abandoned" for c in checks)
    print(f"{len(executed)} action(s) exécutée(s), {dropped} demande(s) abandonnée(s) avant l'action")
    return int(status)


def run_audit(root: Path, agent: str | None, strict: bool) -> int:
    print("== Fiches d'agent")
    status = run_validate(root, agent, write=False, strict=strict)
    for aid in _agents(root, agent):
        try:
            challenge = get(load_agent(root, aid), "platon.challenge") or {}
            if not challenge.get("decision_log"):
                print(f"\n== {aid} : pas de journal déclaré, audit limité à la fiche")
                continue
            print(f"\n== {aid} : intégrité du journal")
            status |= run_verify(root, aid)
            print(f"\n== {aid} : dossiers de décision")
            status |= cmd_check(root, aid)
            print(f"\n== {aid} : vérification après l'action")
            status |= run_followup(root, aid)
            if challenge.get("challenge_set"):
                print(f"\n== {aid} : interrogatoire")
                status |= cmd_challenge(root, aid)
        except PhylaxError as exc:
            print(f"    erreur : {exc}")
            status = 1
    print(f"\n{'✗ Audit : points à corriger' if status else '✓ Audit réussi'}")
    return int(status)


def run_record(root: Path, aid: str, source: str) -> int:
    try:
        text = sys.stdin.read() if source == "-" else Path(source).read_text(encoding="utf-8")
        record = json.loads(text)
    except (OSError, ValueError) as exc:
        raise PhylaxError(f"Dossier illisible : {exc}") from exc
    v = gate(root, aid, record)
    for e in v.errors:
        print(f"    erreur : {e}")
    for w in v.warnings:
        print(f"    avert. : {w}")
    if not v.recorded:
        if v.blocking:
            print("■ Refusé pour un motif de fond : ne pas réessayer, prévenir un humain")
            return 4
        print("✗ Refusé, dossier à corriger : rien n'est consigné, l'action ne doit pas être exécutée")
        return 1
    if v.allowed:
        print(f"✓ Consigné : {record['decision_id']}. L'action peut être exécutée")
        return 0
    print(f"■ Consigné : {record['decision_id']} ({record['outcome']}). L'action ne doit pas être exécutée")
    return 3


def parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("-C", "--root", default=".", help="racine du dépôt à traiter (défaut : dossier courant)")
    one = argparse.ArgumentParser(add_help=False, parents=[common])
    one.add_argument("-a", "--agent", help="identifiant de l'agent (facultatif s'il est seul)")

    ap = argparse.ArgumentParser(prog="phylax", description="Déclarer, valider et auditer des agents IA (P.L.A.T.O.N.).")
    ap.add_argument("--version", action="version", version=f"phylax {__version__}")
    sub = ap.add_subparsers(dest="cmd", required=True, metavar="commande")

    p = sub.add_parser("init", parents=[common], help="créer les fichiers d'un nouvel agent")
    p.add_argument("id", help="identifiant, ex. relance-factures")
    p.add_argument("-l", "--level", type=int, choices=range(5), default=1, help="niveau d'autonomie (défaut : 1)")
    p.add_argument("-t", "--title", help="titre lisible")
    p.add_argument("--ci", action="store_true", help="ajouter le contrôle GitHub Actions")

    p = sub.add_parser("validate", parents=[one], help="contrôler les fiches et écrire FICHE-PLATON.md")
    p.add_argument("--no-fiche", action="store_true", help="ne rien écrire")
    p.add_argument("--strict", action="store_true", help="échouer aussi sur un avertissement")
    p.add_argument("--json", action="store_true", help="sortie JSON")

    p = sub.add_parser("record", parents=[one], help="porte : contrôler et consigner un dossier avant d'agir")
    p.add_argument("file", nargs="?", default="-", help="fichier JSON (défaut : entrée standard)")

    p = sub.add_parser("confirm", parents=[one], help="consigner ce qui s'est passé après une action")
    p.add_argument("decision")
    p.add_argument("-s", "--status", required=True, choices=["confirmed", "mismatch", "unverified", "resolved"])
    p.add_argument("-e", "--evidence", required=True, help="preuve ou explication")
    p.add_argument("--by", help="personne qui constate (obligatoire pour resolved)")

    sub.add_parser("check", parents=[one], help="contrôler les dossiers du journal")
    sub.add_parser("verify", parents=[one], help="vérifier que le journal n'a pas été modifié")
    p = sub.add_parser("explain", parents=[one], help="expliquer une décision à partir de son dossier")
    p.add_argument("decision")
    p = sub.add_parser("challenge", parents=[one], help="interroger l'agent sur ses décisions")
    p.add_argument("decision", nargs="?", help="une décision précise (défaut : toutes)")
    p = sub.add_parser("audit", parents=[one], help="tout contrôler, sans rien écrire (pour l'intégration continue)")
    p.add_argument("--strict", action="store_true", help="échouer aussi sur un avertissement des fiches")
    p = sub.add_parser("skills", help="installer les skills Phylax pour un assistant IA")
    p.add_argument("dest", nargs="?", default=".claude/skills", help="dossier cible (défaut : .claude/skills)")
    p.add_argument("--force", action="store_true", help="remplacer les versions déjà installées")
    return ap


def _dispatch(a: argparse.Namespace) -> int:
    if a.cmd == "skills":
        for name, copied in install_skills(Path(a.dest), a.force):
            print(f"{'✓ installé' if copied else '· déjà présent'} : {Path(a.dest) / name}")
        return 0
    root = Path(a.root).resolve()
    if a.cmd == "init":
        for rel, created in init(root, a.id, a.level, a.title, a.ci):
            print(f"{'✓ créé' if created else '· conservé'} : {rel}")
        print("\nComplétez les passages « À COMPLÉTER », puis lancez : phylax validate"
              "\nLa fiche est en `status: draft` : passez-la à `active` pour que la porte autorise des actions.")
        return 0
    if a.cmd == "validate":
        return run_validate(root, a.agent, not a.no_fiche, a.strict, a.json)
    if a.cmd == "audit":
        return run_audit(root, a.agent, a.strict)
    aid = _one(root, a.agent)
    if a.cmd == "record":
        return run_record(root, aid, a.file)
    if a.cmd == "confirm":
        v = confirm(root, aid, a.decision, a.status, a.evidence, a.by)
        for e in v.errors:
            print(f"    erreur : {e}")
        print(f"✓ Consigné : {a.decision}, {STATUS_LABELS[a.status].lower()}" if v.recorded else "✗ Rien n'est consigné")
        return 0 if v.recorded else 1
    if a.cmd == "check":
        return cmd_check(root, aid)
    if a.cmd == "verify":
        return run_verify(root, aid)
    if a.cmd == "explain":
        return cmd_explain(root, aid, a.decision)
    return cmd_challenge(root, aid, a.decision)


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr, sys.stdin):  # consoles Windows
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    args = parser().parse_args(argv)
    try:
        return _dispatch(args)
    except PhylaxError as exc:
        print(f"phylax : {exc}", file=sys.stderr)
        return 2
