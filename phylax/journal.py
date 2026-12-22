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
from pathlib import Path

from .decisions import check_record, journal_path, read_journal
from .validation import PhylaxError, load_agent, validate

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
        return v
    if "chain" in record:
        v.errors.append("`chain` est réservé au journal : l'agent ne doit pas le fournir")
    errors, v.warnings = check_record(record, meta)
    v.errors += errors
    if v.errors:
        return v

    path = journal_path(root, meta)
    with _lock(path):
        records = read_journal(path)
        broken = verify_chain(records)
        if broken:
            v.errors += [f"Journal altéré, écriture refusée. {e}" for e in broken]
            return v
        if any(r.get("decision_id") == record["decision_id"] for r in records):
            v.errors.append(f"Dossier déjà consigné : {record['decision_id']}")
            return v
        prev = records[-1]["chain"]["hash"] if records else GENESIS
        v.hash = record_hash(record, prev)
        line = json.dumps({**record, "chain": {"prev": prev, "hash": v.hash}}, ensure_ascii=False)
        with path.open("a", encoding="utf-8", newline="\n") as f:
            f.write(line + "\n")
            f.flush()
            os.fsync(f.fileno())
    v.recorded = True
    v.allowed = record["outcome"] == "executed"
    return v
