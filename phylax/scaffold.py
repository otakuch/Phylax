# SPDX-License-Identifier: Apache-2.0
"""Création des fichiers de départ d'un agent et installation des skills."""
from __future__ import annotations

import re
import shutil
from datetime import date, timedelta
from pathlib import Path

import yaml

from .resources import resource_dir
from .validation import PLACEHOLDER, PROFILE, REQUIREMENTS, PhylaxError

T = PLACEHOLDER

# Valeur de départ de chaque champ exigé. Ce qui dépend de l'organisation reste à compléter :
# la validation échoue tant que ces passages n'ont pas reçu de réponse.
DEFAULTS = {
    "principles.charter": ".platon/charte.md",
    "principles.red_lines": [f"{T} : ce que l'agent ne doit jamais faire"],
    "principles.refusal_scenarios": ".platon/evaluations/{id}-refus.md",
    "legality.jurisdiction": [f"{T} : EU, FR, CH…"],
    "legality.risk_class": f"{T} : minimal, limited ou high",
    "accountability.owner": f"{T} : personne ou fonction nommée",
    "accountability.human_gates": [{"action": f"{T} : nom de l'action", "approval": "required"}],
    "accountability.escalation": f"{T} : à qui l'agent remonte un cas imprévu",
    "accountability.kill_switch": f"{T} : comment arrêter l'agent, et qui peut le faire",
    "accountability.blast_radius": {"max_amount_eur": 0, "max_recipients": 1, "reversible": False},
    "accountability.action_log": "append-only",
    "accountability.incident_process": ".platon/incidents.md",
    "transparency.disclosure": True,
    "transparency.trace": {"format": "structured", "retention_days": 365},
    "objectivity.data_provenance": f"{T} : d'où viennent les données utilisées",
    "objectivity.eval_set": ".platon/evaluations/{id}-biais.md",
    "neutrality.model_providers": [{"name": f"{T} : modèle utilisé", "region": f"{T} : EU, CH…", "role": "primary"}],
    "neutrality.portability": False,
    "identity.credential": "dedicated",
    "identity.delegated_by": f"{T} : qui mandate l'agent",
    "identity.scopes": {"allow": [f"{T} : actions permises"], "deny": [f"{T} : actions interdites"]},
    "identity.certifications": [{"skill": f"{T} : compétence", "issued_by": f"{T} : qui l'atteste",
                                 "evidence": f"{T} : preuve"}],
    "runtime.max_steps": 10,
    "runtime.step_reliability_target": 0.99,
    "runtime.max_duration": "PT1H",
    "runtime.checkpoints": {"every_steps": 5, "resumable": True},
    "runtime.orchestration": {"role": "standalone"},
    "learning.mode": "frozen",
    "interfaces.consumes": [{"name": f"{T} : service utilisé", "protocol": "mcp"}],
    "challenge.canvas": ".platon/canvas/{id}.md",
    "challenge.decision_record": "required",
    "challenge.decision_log": "journal/{id}.jsonl",
    "challenge.challenge_set": ".platon/challenge/{id}.yaml",
    "challenge.min_score": 1.0,
    "challenge.sampling": {"every": "P1M", "size": 10},
}

# Gabarit → destination. Le niveau est celui à partir duquel le fichier est exigé.
FILES = [
    (0, "charte.md", ".platon/charte.md"),
    (0, "registre.md", ".platon/registre.md"),
    (1, "canvas-platon.md", ".platon/canvas/{id}.md"),
    (3, "incidents.md", ".platon/incidents.md"),
    (3, "evaluation-refus.md", ".platon/evaluations/{id}-refus.md"),
    (3, "evaluation-biais.md", ".platon/evaluations/{id}-biais.md"),
    (3, "interrogatoire.yaml", ".platon/challenge/{id}.yaml"),
]

BODY = f"""
# __TITRE__

## Mission

{T} : ce que fait l'agent, pour qui, et ce qu'il ne fait pas.

## Étapes

1. {T}

## Limites connues

- {T}
"""


def _agent_md(agent_id: str, level: int, title: str, review: str) -> str:
    platon: dict = {"profile": PROFILE, "autonomy_level": level}
    order = ["principles", "legality", "accountability", "transparency", "objectivity", "neutrality",
             "identity", "runtime", "learning", "interfaces", "challenge"]
    fields = [f for lvl in range(level + 1) for f in REQUIREMENTS[lvl]]
    for block in order:
        for f in fields:
            if f.startswith(block + "."):
                value = DEFAULTS[f]
                platon.setdefault(block, {})[f.split(".", 1)[1]] = (
                    value.replace("{id}", agent_id) if isinstance(value, str) else value)
    if level >= 2:
        platon.setdefault("runtime", {})["verification_loop"] = {"max_attempts": 3, "after_action": "required"}
    platon["legality"].update(ai_act_role=f"{T} : provider, deployer…", personal_data=True,
                              legal_basis=f"{T} : base légale (ou personal_data: false)")
    meta = {"schema_version": "phylax.resource.v1", "id": agent_id, "type": "agent", "title": title,
            "description": f"{T} : une phrase", "status": "draft",
            "review_by": date.fromisoformat(review), "platon": platon}
    head = yaml.safe_dump(meta, allow_unicode=True, sort_keys=False, width=110)
    return f"---\n{head}---\n" + BODY.replace("__TITRE__", title)


def init(root: Path, agent_id: str, level: int, title: str | None = None, ci: bool = False) -> list[tuple[str, bool]]:
    """Crée les fichiers manquants. Ne remplace jamais un fichier existant."""
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", agent_id):
        raise PhylaxError("Identifiant d'agent invalide : minuscules, chiffres et tirets seulement (ex. relance-factures)")
    if (root / ".ai/agents" / agent_id / "AGENT.md").exists():
        raise PhylaxError(f"L'agent {agent_id} existe déjà")
    title = title or "Agent " + agent_id.replace("-", " ")
    review = (date.today() + timedelta(days=182)).isoformat()
    todo = [(f".ai/agents/{agent_id}/AGENT.md", _agent_md(agent_id, level, title, review))]
    tpl = resource_dir("templates")
    for lvl, src, dest in FILES:
        if level >= lvl:
            text = (tpl / src).read_text(encoding="utf-8")
            for a, b in (("__ID__", agent_id), ("__TITRE__", title), ("__DATE__", date.today().isoformat()),
                         ("__REVUE__", review)):
                text = text.replace(a, b)
            todo.append((dest.replace("{id}", agent_id), text))
    if level >= 2:
        todo.append((f"journal/{agent_id}.jsonl", ""))
    if ci:
        todo.append((".github/workflows/phylax.yml", (tpl / "github-workflow.yml").read_text(encoding="utf-8")))
    report = []
    for rel, text in todo:
        path = root / rel
        created = not path.exists()
        if created:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8", newline="\n")
        report.append((rel, created))
    return report


def available_skills() -> list[Path]:
    return sorted(p.parent for p in resource_dir("skills").glob("*/SKILL.md"))


def install_skills(dest: Path, force: bool = False) -> list[tuple[str, bool]]:
    report = []
    for src in available_skills():
        target = dest / src.name
        copy = force or not target.exists()
        if copy:
            shutil.copytree(src, target, dirs_exist_ok=True)
        report.append((src.name, copy))
    return report
