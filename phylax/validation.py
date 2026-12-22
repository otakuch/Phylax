# SPDX-License-Identifier: Apache-2.0
"""Validation des fiches d'agent (profil platon.profile.v1).

Vérifie la présence et la cohérence des déclarations, pas leur véracité.
"""
from __future__ import annotations

import json
import re
from datetime import date
from functools import lru_cache
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

from .resources import resource_dir

PROFILE = "platon.profile.v1"

# Exigences cumulatives par niveau d'autonomie (voir spec/autonomie.md).
REQUIREMENTS: dict[int, list[str]] = {
    0: ["principles.charter", "legality.jurisdiction", "legality.risk_class",
        "accountability.owner", "transparency.disclosure"],
    1: ["principles.red_lines", "objectivity.data_provenance",
        "neutrality.model_providers", "challenge.canvas"],
    2: ["accountability.human_gates", "accountability.escalation",
        "transparency.trace", "identity.credential", "identity.delegated_by",
        "identity.scopes", "challenge.decision_record", "challenge.decision_log"],
    3: ["accountability.kill_switch", "accountability.blast_radius",
        "accountability.action_log", "accountability.incident_process",
        "principles.refusal_scenarios", "objectivity.eval_set",
        "neutrality.portability", "learning.mode", "runtime.max_steps",
        "runtime.step_reliability_target", "challenge.challenge_set",
        "challenge.min_score"],
    4: ["runtime.max_duration", "runtime.checkpoints", "runtime.orchestration",
        "identity.certifications", "interfaces.consumes", "challenge.sampling"],
}

PATH_FIELDS = ["principles.charter", "principles.refusal_scenarios",
               "legality.impact_assessment", "accountability.incident_process",
               "objectivity.eval_set", "learning.update_gate.regression_eval",
               "challenge.canvas", "challenge.challenge_set", "challenge.decision_log"]

PILLARS = [
    ("P", "Principes", "principles"),
    ("L", "Légalité", "legality"),
    ("A", "Accountabilité", "accountability"),
    ("T", "Transparence", "transparency"),
    ("O", "Objectivité", "objectivity"),
    ("N", "Neutralité", "neutrality"),
    ("+", "Identité", "identity"),
    ("+", "Exécution", "runtime"),
    ("+", "Apprentissage", "learning"),
    ("+", "Interfaces", "interfaces"),
    ("?", "Questionnement", "challenge"),
]

RELIABILITY_FLOOR = 0.8
PLACEHOLDER = "À COMPLÉTER"
REGISTRY = ".platon/registre.md"


class Blocking(str):
    """Motif de fond : réécrire le dossier ne peut pas le lever, il faut un humain."""


class PhylaxError(Exception):
    """Erreur d'usage, affichée telle quelle à l'utilisateur."""


@lru_cache
def _validator(name: str) -> Draft202012Validator:
    schema = json.loads((resource_dir("schema") / f"{name}.schema.json").read_text(encoding="utf-8"))
    return Draft202012Validator(schema)


def schema_errors(name: str, data: dict) -> list[str]:
    """Écarts au schéma JSON. Les champs encore à compléter sont signalés ailleurs."""
    plain = json.loads(json.dumps(data, default=str))
    out = []
    for e in sorted(_validator(name).iter_errors(plain), key=lambda e: [str(x) for x in e.absolute_path]):
        if isinstance(e.instance, str) and PLACEHOLDER in e.instance:
            continue
        where = ".".join(str(x) for x in e.absolute_path) or "(racine)"
        if e.validator == "enum":
            detail = f"valeur « {e.instance} » hors de {', '.join(map(str, e.validator_value))}"
        elif e.validator == "type":
            detail = f"type attendu : {e.validator_value}"
        elif e.validator == "required":
            absent = [k for k in e.validator_value if k not in e.instance]
            detail = f"champ manquant : {', '.join(absent)}"
        else:
            detail = e.message
        out.append(f"Schéma, `{where}` : {detail}")
    return list(dict.fromkeys(out))


def placeholders(value, prefix="") -> list[str]:
    """Chemins des champs qui contiennent encore « À COMPLÉTER »."""
    if isinstance(value, dict):
        return [x for k, v in value.items() for x in placeholders(v, f"{prefix}.{k}" if prefix else str(k))]
    if isinstance(value, list):
        return list(dict.fromkeys(x for v in value for x in placeholders(v, prefix)))
    return [prefix] if isinstance(value, str) and PLACEHOLDER in value else []


def inside(root: Path, rel: str) -> Path:
    """Chemin sous la racine ; refuse une déclaration qui en sort."""
    path = (root / rel).resolve()
    if not path.is_relative_to(root.resolve()):
        raise PhylaxError(f"Chemin hors du dépôt : {rel}")
    return path


def agent_ids(root: Path) -> list[str]:
    return sorted(p.parent.name for p in root.glob(".ai/agents/*/AGENT.md"))


def load_agent(root: Path, agent_id: str) -> dict:
    path = root / ".ai" / "agents" / agent_id / "AGENT.md"
    if not path.is_file():
        known = ", ".join(agent_ids(root)) or "aucun"
        raise PhylaxError(f"Agent introuvable : {agent_id} (agents présents : {known})")
    try:
        return read_front_matter(path)
    except (ValueError, yaml.YAMLError) as exc:
        raise PhylaxError(f"{path} : en-tête illisible ({exc})") from exc


def get(data: dict, dotted: str):
    cur = data
    for part in dotted.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return None
        cur = cur[part]
    return cur


def is_empty(value) -> bool:
    return value is None or value == "" or value == [] or value == {}


def read_front_matter(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|$)", text.lstrip("\ufeff"), re.S)
    if not m:
        raise ValueError("en-tête YAML absent ou non fermé")
    data = yaml.safe_load(m.group(1)) or {}
    if not isinstance(data, dict):
        raise ValueError("l'en-tête doit être une liste de champs")
    return data


def validate(meta: dict, root: Path) -> tuple[list[str], list[str], dict]:
    errors: list[str] = []
    warnings: list[str] = []
    info: dict = {}

    for key in ("schema_version", "id", "type", "description"):
        if is_empty(meta.get(key)):
            errors.append(f"Champ d'en-tête obligatoire manquant : `{key}`")
    if meta.get("schema_version") not in (None, "phylax.resource.v1"):
        errors.append("`schema_version` doit valoir `phylax.resource.v1`")
    if meta.get("type") != "agent":
        errors.append("Le profil PLATON s'applique aux ressources `type: agent`")

    p = meta.get("platon")
    if not isinstance(p, dict):
        errors.append("Bloc `platon:` absent")
        return errors, warnings, info
    if p.get("profile") != PROFILE:
        errors.append(f"`platon.profile` doit valoir `{PROFILE}`")

    level = p.get("autonomy_level")
    if isinstance(level, bool) or not isinstance(level, int) or not 0 <= level <= 4:
        errors.append("`platon.autonomy_level` doit être un entier de 0 à 4")
        return errors, warnings, info
    info["level"] = level
    errors += schema_errors("platon.profile.v1", p)
    for field in placeholders(meta):
        errors.append(f"`{field.removeprefix('platon.')}` reste à compléter")

    # Exigences cumulatives
    missing = []
    for lvl in range(level + 1):
        for field in REQUIREMENTS[lvl]:
            value = get(p, field)
            if field == "identity.certifications":
                if not value:
                    missing.append((lvl, field))
            elif is_empty(value) and value is not False:
                missing.append((lvl, field))
    for lvl, field in missing:
        errors.append(f"Niveau {level} : `{field}` exigé (dès le niveau {lvl})")
    info["missing"] = [f for _, f in missing]

    # Règles conditionnelles
    risk = get(p, "legality.risk_class")
    if risk == "prohibited":
        errors.append("`risk_class: prohibited` : pratique interdite, déploiement impossible")
    if risk == "high" and is_empty(get(p, "legality.impact_assessment")):
        errors.append("Risque élevé : `legality.impact_assessment` obligatoire")
    if get(p, "legality.personal_data") is True and is_empty(get(p, "legality.legal_basis")):
        errors.append("Données personnelles : `legality.legal_basis` obligatoire")

    if get(p, "learning.mode") == "weights":
        gate = get(p, "learning.update_gate") or {}
        for k in ("approval", "regression_eval", "rollback"):
            if is_empty(gate.get(k)) and gate.get(k) is not False:
                errors.append(f"Apprentissage des poids : `learning.update_gate.{k}` obligatoire")
        if gate.get("rollback") is False:
            errors.append("Apprentissage des poids sans retour arrière possible")

    loop = get(p, "runtime.verification_loop")
    if level >= 3 and not (isinstance(loop, dict) and loop.get("after_action") == "required"):
        warnings.append("Agent autonome sans boucle de vérification obligatoire après l'action "
                        "(`runtime.verification_loop.after_action: required`)")

    orch = get(p, "runtime.orchestration") or {}
    if orch.get("role") == "orchestrator":
        if is_empty(orch.get("delegation_depth_max")):
            errors.append("Orchestrateur : `delegation_depth_max` obligatoire")
        if orch.get("inherit_constraints") is not True:
            errors.append("Orchestrateur : `inherit_constraints: true` obligatoire")

    if level >= 2 and get(p, "identity.credential") == "shared-key":
        errors.append("Dès le niveau 2, une clé partagée n'est pas une identité d'agent acceptable")
    if level >= 3 and get(p, "accountability.action_log") not in (None, "append-only"):
        errors.append("Dès le niveau 3, le journal d'actions doit être `append-only`")

    # Fiabilité estimée d'une tâche complète
    rel, steps = get(p, "runtime.step_reliability_target"), get(p, "runtime.max_steps")
    if isinstance(rel, (int, float)) and isinstance(steps, int) and steps > 0:
        task = rel ** steps
        info["task_reliability"] = task
        if task < RELIABILITY_FLOOR:
            warnings.append(
                f"Fiabilité estimée d'une tâche de {steps} étapes : {task:.0%} "
                f"(< {RELIABILITY_FLOOR:.0%}). Réduire `max_steps`, ajouter des "
                "points de reprise ou des portes humaines.")

    # Revue
    review = meta.get("review_by")
    if review is None:
        warnings.append("`review_by` absent : aucune date de revue (veille, pilier L)")
    elif isinstance(review, date) and review < date.today():
        warnings.append(f"Date de revue dépassée ({review})")

    # Fichiers référencés : présents, dans le dépôt, et remplis
    for field in PATH_FIELDS:
        value = get(p, field)
        if not isinstance(value, str) or PLACEHOLDER in value:
            continue
        try:
            target = inside(root, value)
        except PhylaxError as exc:
            errors.append(f"`{field}` : {exc}")
            continue
        if not target.is_file():
            errors.append(f"`{field}` pointe vers un fichier absent : {value}")
        elif field != "challenge.decision_log":
            n = target.read_text(encoding="utf-8").count(PLACEHOLDER)
            if n:
                errors.append(f"{value} : {n} passage(s) à compléter")

    card = root / ".ai/agents" / str(meta.get("id")) / "AGENT.md"
    if card.is_file():
        n = re.sub(r"\A---.*?\n---", "", card.read_text(encoding="utf-8"), count=1, flags=re.S).count(PLACEHOLDER)
        if n:
            errors.append(f"Corps de la fiche : {n} passage(s) à compléter")

    # Registre de l'organisation (questions PLATON communes à tous les agents)
    registry = root / REGISTRY
    if not registry.is_file():
        warnings.append(f"Registre de l'organisation absent ({REGISTRY})")
    else:
        if PLACEHOLDER in registry.read_text(encoding="utf-8"):
            warnings.append(f"Registre de l'organisation incomplet ({REGISTRY})")
        try:
            due = read_front_matter(registry).get("review_by")
        except (ValueError, yaml.YAMLError):
            due = None
            warnings.append(f"En-tête du registre illisible ({REGISTRY})")
        if isinstance(due, date) and due < date.today():
            warnings.append(f"Revue du registre dépassée ({due})")

    # Canvas : chaque pilier répondu, avec un renvoi vers un champ ou un fichier
    canvas = get(p, "challenge.canvas")
    if isinstance(canvas, str) and (root / canvas).is_file():
        text = (root / canvas).read_text(encoding="utf-8")
        sections = re.split(r"^## ", text, flags=re.M)[1:]
        found = {sec[:1]: sec for sec in sections if sec[:1] in "PLATON"}
        for code in "PLATON":
            sec = found.get(code)
            if sec is None:
                errors.append(f"Canvas : pilier {code} absent")
            elif re.search(r"→[ \t]*$", sec, re.M):
                errors.append(f"Canvas : pilier {code}, réponse ou renvoi (→) laissé vide")
            elif "→" not in sec:
                warnings.append(f"Canvas : réponses du pilier {code} sans renvoi (→) vers un champ ou un fichier")
    if level >= 2 and get(p, "challenge.decision_record") not in (None, "required"):
        errors.append("Dès le niveau 2, `challenge.decision_record` doit valoir `required`")
    ms = get(p, "challenge.min_score")
    if ms is not None and not (isinstance(ms, (int, float)) and 0 < ms <= 1):
        errors.append("`challenge.min_score` doit être compris entre 0 et 1")

    # Déclarations sans mécanisme associé
    if get(p, "principles.red_lines") and is_empty(get(p, "principles.refusal_scenarios")):
        warnings.append("Lignes rouges déclarées sans scénarios de refus : simple instruction")
    if get(p, "accountability.human_gates") and level >= 2:
        warnings.append("Portes humaines déclarées : vérifier qu'elles sont appliquées par "
                        "le harnais (confirmation en deux temps), pas seulement par le prompt")

    return errors, warnings, info


def fiche(meta: dict, errors, warnings, info) -> str:
    p = meta.get("platon") or {}
    lines = [
        f"# Fiche PLATON : {meta.get('title') or meta.get('id')}",
        "",
        f"Générée le {date.today().isoformat()} par `phylax validate`. "
        "Ne pas modifier à la main.",
        "",
        f"- **Agent** : `{meta.get('id')}`",
        f"- **Niveau d'autonomie** : {info.get('level', '?')}",
        f"- **Responsable** : {get(p, 'accountability.owner') or '-'}",
        f"- **Classe de risque** : {get(p, 'legality.risk_class') or '-'}",
        f"- **Revue avant le** : {meta.get('review_by') or '-'}",
    ]
    if "task_reliability" in info:
        lines.append(f"- **Fiabilité estimée d'une tâche complète** : {info['task_reliability']:.0%}")
    lines.append(f"- **Verdict** : {'✅ conforme au profil' if not errors else '❌ non conforme'}")
    lines += ["", "## Couverture par pilier", "", "| | Pilier | Champs déclarés | Manquants exigés |", "|---|---|---|---|"]
    missing = info.get("missing", [])
    for code, name, key in PILLARS:
        block = p.get(key) or {}
        declared = [k for k, v in block.items() if not is_empty(v) or v is False] if isinstance(block, dict) else []
        miss = [m.split(".", 1)[1] for m in missing if m.startswith(key + ".")]
        lines.append(f"| {code} | {name} | {', '.join(declared) or '-'} | {', '.join(miss) or '-'} |")
    if errors:
        lines += ["", "## Erreurs", ""] + [f"- {e}" for e in errors]
    if warnings:
        lines += ["", "## Avertissements", ""] + [f"- {w}" for w in warnings]
    lines += ["", "> Cette fiche atteste la présence et la cohérence des déclarations, "
              "pas leur véracité ni leur application effective.", ""]
    return "\n".join(lines)


