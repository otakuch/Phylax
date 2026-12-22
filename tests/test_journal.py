import json
from concurrent.futures import ThreadPoolExecutor

import pytest
from conftest import AGENT, EXAMPLE

from phylax import gate
from phylax.decisions import read_journal
from phylax.journal import verify_chain


def fill(repo, record, n=3):
    for i in range(n):
        assert gate(repo, AGENT, {**record, "decision_id": f"d-{i}"}).allowed
    return repo / "journal/decisions.jsonl"


def edit_agent(repo, old, new):
    path = repo / ".ai/agents" / AGENT / "AGENT.md"
    text = path.read_text(encoding="utf-8")
    assert old in text
    path.write_text(text.replace(old, new), encoding="utf-8")


def test_autorise_et_consigne(repo, record):
    v = gate(repo, AGENT, record)
    assert v.allowed and v.recorded and v.hash
    assert verify_chain(read_journal(repo / "journal/decisions.jsonl")) == []


def test_propose_est_consigne_mais_pas_autorise(repo, record):
    v = gate(repo, AGENT, {**record, "outcome": "proposed"})
    assert v.recorded and not v.allowed


def test_refus_n_ecrit_rien(repo, record):
    record["mandate"]["instruction_source"] = "data"
    v = gate(repo, AGENT, record)
    assert v.errors and not v.allowed and not v.recorded
    assert (repo / "journal/decisions.jsonl").read_text(encoding="utf-8") == ""


def test_doublon_refuse(repo, record):
    assert gate(repo, AGENT, record).allowed
    assert "déjà consigné" in gate(repo, AGENT, record).errors[0]


def test_agent_suspendu_ne_peut_pas_agir(repo, record):
    edit_agent(repo, "status: active", "status: suspended")
    assert not gate(repo, AGENT, record).allowed


def test_fiche_non_conforme_ne_peut_pas_agir(repo, record):
    edit_agent(repo, "risk_class: limited", "risk_class: prohibited")
    assert not gate(repo, AGENT, record).allowed


def test_chaine_reservee_au_journal(repo, record):
    assert not gate(repo, AGENT, {**record, "chain": {"prev": "0", "hash": "0"}}).recorded


@pytest.mark.parametrize("tamper, expected", [
    (lambda ls: [ls[0], ls[1].replace("28 jours", "3 jours"), ls[2]], "modifié"),
    (lambda ls: [ls[0], ls[2]], "rompue"),
    (lambda ls: [ls[1], ls[0], ls[2]], "rompue"),
    (lambda ls: [json.dumps({k: v for k, v in json.loads(ls[0]).items() if k != "chain"})] + ls[1:], "sans passer"),
])
def test_alteration_detectee(repo, record, tamper, expected):
    path = fill(repo, record)
    path.write_text("\n".join(tamper(path.read_text(encoding="utf-8").splitlines())) + "\n", encoding="utf-8")
    assert any(expected in e for e in verify_chain(read_journal(path)))
    assert not gate(repo, AGENT, {**record, "decision_id": "suite"}).recorded


def test_ecritures_simultanees(repo, record):
    with ThreadPoolExecutor(8) as pool:
        verdicts = list(pool.map(lambda i: gate(repo, AGENT, {**record, "decision_id": f"p-{i}"}), range(24)))
    records = read_journal(repo / "journal/decisions.jsonl")
    assert all(v.allowed for v in verdicts) and len(records) == 24 and verify_chain(records) == []


def test_exemple_publie_intact():
    assert verify_chain(read_journal(EXAMPLE / "journal/decisions.jsonl")) == []
