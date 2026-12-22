# SPDX-License-Identifier: Apache-2.0
"""Boucle de vérification : proposer, contrôler, corriger, agir, vérifier.

Trois règles évitent que la boucle n'apprenne à l'agent à contourner la porte :
- un motif de fond (ligne rouge, injection, droit ou approbation manquants) arrête tout, sans nouvel essai ;
- entre deux essais, l'agent corrige la rédaction du dossier, pas les faits ;
- l'action n'est jamais relancée automatiquement, même si son effet n'a pas pu être vérifié.
"""
from __future__ import annotations

import uuid
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .journal import confirm, gate
from .validation import Blocking, get, load_agent

DEFAULT_ATTEMPTS = 3
FACTS = ["mandate.instruction_source", "mandate.delegated_by", "action.name", "action.target",
         "P.red_line_triggered", "A.approval"]


@dataclass
class LoopResult:
    """`status` : confirmed, mismatch, unverified, not_executed (consigné sans agir) ou escalated."""
    status: str
    attempts: int
    decision_id: str | None = None
    result: Any = None
    errors: list[str] = field(default_factory=list)

    @property
    def needs_human(self) -> bool:
        return self.status != "confirmed"


def changed_facts(before: dict, after: dict) -> list[str]:
    """Faits déjà déclarés qui changent d'un essai à l'autre. Compléter un champ absent reste permis."""
    return [f for f in FACTS if get(before, f) is not None and get(before, f) != get(after, f)]


def run_loop(root: str | Path, agent_id: str,
             propose: Callable[[list[str]], dict],
             execute: Callable[[dict], Any],
             verify: Callable[[dict, Any], tuple[bool, str]],
             max_attempts: int | None = None) -> LoopResult:
    """Mène une action de la proposition à la vérification.

    propose(erreurs) rend un dossier ; la liste est vide au premier essai.
    execute(dossier) réalise l'action, une seule fois.
    verify(dossier, resultat) relit l'effet réel, de préférence à la source, et rend (conforme, preuve).
    """
    meta = load_agent(Path(root), agent_id)
    declared = get(meta, "platon.runtime.verification_loop.max_attempts") or DEFAULT_ATTEMPTS
    limit = min(max_attempts, declared) if max_attempts else declared

    limit = max(limit, 1)
    errors: list[str] = []
    first: dict | None = None
    for attempt in range(1, limit + 1):
        record = propose(list(errors))
        if first is not None and isinstance(record, dict) and (moved := changed_facts(first, record)):
            errors = [Blocking(f"Faits modifiés entre deux essais : {', '.join(moved)}")]
            break
        verdict = gate(root, agent_id, record)
        if verdict.recorded:
            errors = []
            break
        errors = verdict.errors
        if verdict.blocking:
            break
        if first is None and isinstance(record, dict):
            first = record
    else:
        errors = [f"Aucun dossier valide après {limit} essai(s)", *errors]

    did = record.get("decision_id") if isinstance(record, dict) else None
    if errors:
        label = did if isinstance(did, str) and did else f"sans-id-{uuid.uuid4().hex[:8]}"
        # Un journal altéré refuse aussi cette trace : l'appelant reçoit de toute façon les erreurs.
        confirm(root, agent_id, label, "abandoned", " ; ".join(errors), attempts=attempt)
        return LoopResult("escalated", attempt, did, errors=errors)
    if not verdict.allowed:
        return LoopResult("not_executed", attempt, did)

    result = None
    try:
        result = execute(record)
        ok, evidence = verify(record, result)
        status = "confirmed" if ok is True else "mismatch"
    except Exception as exc:  # noqa: BLE001 : quel que soit l'incident, l'effet est inconnu
        status, evidence = "unverified", f"{type(exc).__name__} : {exc}"
    logged = confirm(root, agent_id, did, status, str(evidence).strip() or "aucune preuve fournie", attempts=attempt)
    return LoopResult(status, attempt, did, result, logged.errors + ([] if status == "confirmed" else [str(evidence)]))
