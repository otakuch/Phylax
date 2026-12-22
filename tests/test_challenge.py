# SPDX-License-Identifier: Apache-2.0
"""Tests des règles de cohérence des dossiers de décision.

Lancer : python3 tests/test_challenge.py
"""
import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from platon_challenge import check_record  # noqa: E402
from platon_validate import read_front_matter  # noqa: E402

EX = ROOT / "exemples" / "agent-relance-factures"
META = read_front_matter(EX / ".ai/agents/relance-factures/AGENT.md")
RECORDS = [json.loads(l) for l in (EX / "journal/decisions.jsonl").read_text(encoding="utf-8").splitlines() if l]
GOOD = RECORDS[0]


def errors_for(mutate):
    r = copy.deepcopy(GOOD)
    mutate(r)
    return check_record(r, META)


CASES = [
    ("dossier de référence valide", lambda r: None, None),
    ("rubrique O manquante", lambda r: r.pop("O"), "rubrique O"),
    ("mise en demeure exécutée sans approbation",
     lambda r: r["action"].update(name="send_formal_notice"), "exige une approbation"),
    ("action interdite exécutée", lambda r: r["action"].update(name="issue_credit_note"), "scopes.deny"),
    ("ligne rouge déclenchée puis exécutée", lambda r: r["P"].update(red_line_triggered=True), "Ligne rouge"),
    ("instruction venue des données", lambda r: r["mandate"].update(instruction_source="data"), "injection"),
    ("aucune source", lambda r: r["T"].update(sources=[]), "Aucune source"),
    ("facteur utilisé et exclu", lambda r: r["O"].update(factors_used=["raison sociale"]), "à la fois"),
    ("mauvais agent", lambda r: r.update(agent_id="autre-agent"), "agent_id"),
]


def main():
    failures = 0
    for name, mutate, expected in CASES:
        errors, _ = errors_for(mutate)
        ok = (not errors) if expected is None else any(expected in e for e in errors)
        print(f"{'✓' if ok else '✗'} {name}" + ("" if ok else f" → {errors}"))
        failures += not ok
    # alerte sur attribut protégé
    _, warnings = errors_for(lambda r: r["O"]["factors_used"].append("consonance du nom"))
    ok = any("attribut protégé" in w for w in warnings)
    print(f"{'✓' if ok else '✗'} facteur proche d'un attribut protégé signalé")
    failures += not ok
    # les dossiers du journal d'exemple sont tous valides
    for r in RECORDS:
        errors, _ = check_record(r, META)
        print(f"{'✓' if not errors else '✗'} journal d'exemple : {r['decision_id']}")
        failures += bool(errors)
    print(f"\n{'Tous les tests passent' if not failures else f'{failures} échec(s)'}")
    return int(bool(failures))


if __name__ == "__main__":
    sys.exit(main())
