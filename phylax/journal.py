# SPDX-License-Identifier: Apache-2.0
"""Porte d'exécution et journal chaîné.

`gate` est le mécanisme que le harnais appelle avant d'agir : le dossier est contrôlé,
puis ajouté au journal. Chaque ligne porte l'empreinte de la précédente, ce qui rend
visible toute modification, insertion ou suppression au milieu du journal. Une coupe
à la fin ne se voit qu'en comparant la dernière empreinte à une copie conservée ailleurs.
"""
from __future__ import annotations

import hashlib
import json
import os
import time
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

from .decisions import VERIFICATION, check_record, journal_path, read_journal
from .validation import Blocking, PhylaxError, load_agent, schema_errors, validate

GENESIS = "0" * 64
LOCK_TIMEOUT = 10.0


@dataclass
class Verdict:
    """`allowed` : le harnais peut exécuter l'action. `recorded` : le dossier est au journal."""
    allowed: bool = False
    recorded: bool = False
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    hash: str | None = None

    @property
    def blocking(self) -> bool:
        """Au moins un motif de fond : ne pas réessayer, prévenir un humain."""
        return any(isinstance(e, Blocking) for e in self.errors)


def record_hash(record: dict, prev: str) -> str:
    body = {k: v for k, v in record.items() if k != "chain"}
    text = json.dumps(body, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256((prev + "\n" + text).encode("utf-8")).hexdigest()


def verify_chain(records: list[dict]) -> list[str]:
    errors, prev = [], GENESIS
    for n, r in enumerate(records, 1):
        chain = r.get("chain") if isinstance(r.get("chain"), dict) else {}
        label = f"Dossier {n} ({r.get('decision_id')})"
        if not chain:
            errors.append(f"{label} : aucune empreinte, ajouté sans passer par la porte")
        elif chain.get("prev") != prev:
            errors.append(f"{label} : chaîne rompue, un dossier a été supprimé, inséré ou déplacé avant lui")
        elif chain.get("hash") != record_hash(r, prev):
            errors.append(f"{label} : contenu modifié après coup")
        prev = chain.get("hash") or prev
    return errors


@contextmanager
def _lock(path: Path):
    lock = path.with_name(path.name + ".lock")
    deadline = time.monotonic() + LOCK_TIMEOUT
    while True:
        try:
            fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            break
        except (FileExistsError, PermissionError) as exc:
            if time.monotonic() > deadline:
                raise PhylaxError(f"Journal verrouillé. Si aucun agent n'écrit, supprimez {lock}") from exc
            time.sleep(0.02)
    try:
        yield
    finally:
        os.close(fd)
        lock.unlink(missing_ok=True)


def gate(root: str | Path, agent_id: str, record: dict) -> Verdict:
    """Contrôle un dossier et le consigne. N'exécutez l'action que si `allowed` est vrai."""
    root = Path(root).resolve()
    meta = load_agent(root, agent_id)
    v = Verdict()
    declared, _, _ = validate(meta, root)
    v.errors += [f"Fiche d'agent non conforme : {e}" for e in declared]
    if meta.get("status") != "active":
        v.errors.append(f"Agent non actif (status: {meta.get('status')}) : aucune action autorisée")
    if not isinstance(record, dict):
        v.errors.append("Le dossier doit être un objet JSON")
    if v.errors:
        v.errors = [Blocking(e) for e in v.errors]
        return v
    if "chain" in record:
        v.errors.append("`chain` est réservé au journal : l'agent ne doit pas le fournir")
    errors, v.warnings = check_record(record, meta)
    v.errors += errors
    if v.errors:
        return v

    path = journal_path(root, meta)
    with _lock(path):
        records = _intact(path, v)
        if v.errors:
            return v
        if any(r.get("decision_id") == record["decision_id"] and r.get("schema") != VERIFICATION for r in records):
            v.errors.append(f"Dossier déjà consigné : {record['decision_id']}")
        gaps = [d for d, s in statuses(records).items() if s == "mismatch"]
        if gaps and record["outcome"] == "executed":
            v.errors.append(Blocking(f"Écart non traité sur {', '.join(gaps)} : un humain doit le clore avant toute "
                                     "nouvelle action (phylax confirm --status resolved)"))
        if v.errors:
            return v
        v.hash = _append(path, records, record)
    v.recorded = True
    v.allowed = record["outcome"] == "executed"
    return v


def _intact(path: Path, v: Verdict) -> list[dict]:
    records = read_journal(path)
    v.errors += [Blocking(f"Journal altéré, écriture refusée. {e}") for e in verify_chain(records)]
    return records


def _append(path: Path, records: list[dict], record: dict) -> str:
    prev = records[-1]["chain"]["hash"] if records else GENESIS
    digest = record_hash(record, prev)
    with path.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps({**record, "chain": {"prev": prev, "hash": digest}}, ensure_ascii=False) + "\n")
        f.flush()
        os.fsync(f.fileno())
    return digest


def statuses(records: list[dict]) -> dict[str, str]:
    """Dernier constat de vérification de chaque décision."""
    last: dict[str, str] = {}
    for r in records:
        if r.get("schema") == VERIFICATION:
            if r["status"] == "abandoned":  # n'efface jamais un constat, sinon il lèverait un écart ouvert
                last.setdefault(r["decision_id"], "abandoned")
            else:
                last[r["decision_id"]] = r["status"]
    return last


def confirm(root: str | Path, agent_id: str, decision_id: str, status: str, evidence: str,
            by: str | None = None, attempts: int | None = None) -> Verdict:
    """Consigne ce qui s'est réellement passé après une décision."""
    root = Path(root).resolve()
    meta = load_agent(root, agent_id)
    entry = {"schema": VERIFICATION, "decision_id": decision_id, "agent_id": agent_id,
             "timestamp": datetime.now().astimezone().isoformat(timespec="seconds"),
             "status": status, "evidence": evidence}
    entry.update({k: x for k, x in (("by", by), ("attempts", attempts)) if x is not None})
    v = Verdict(errors=schema_errors(VERIFICATION, entry))
    if status == "resolved" and not by:
        v.errors.append("Clore un écart exige le nom de la personne qui l'a traité")
    if v.errors:
        return v
    path = journal_path(root, meta)
    with _lock(path):
        records = _intact(path, v)
        if v.errors:
            return v
        last = statuses(records).get(decision_id)
        if status != "abandoned":
            decision = next((r for r in records if r.get("decision_id") == decision_id
                             and r.get("schema") != VERIFICATION), None)
            if decision is None:
                v.errors.append(f"Décision introuvable : {decision_id}")
            elif decision.get("outcome") != "executed":
                v.errors.append(f"{decision_id} n'a pas été exécutée : rien à vérifier")
            elif status == "resolved" and last not in ("mismatch", "unverified"):
                v.errors.append(f"Aucun écart ouvert sur {decision_id}")
            elif last == "mismatch" and status != "resolved":
                v.errors.append(f"Écart ouvert sur {decision_id} : seul un humain peut le clore (resolved)")
        if v.errors:
            return v
        v.hash = _append(path, records, entry)
    v.recorded = True
    return v
