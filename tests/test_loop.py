import copy

import pytest
from conftest import AGENT

from phylax import confirm, gate, run_loop
from phylax.cli import main
from phylax.decisions import read_journal
from phylax.journal import statuses, verify_chain


class Agent:
    """Agent simulé : rend ses dossiers l'un après l'autre et note ce qu'on lui demande."""

    def __init__(self, *records):
        self.records, self.feedback, self.sent = list(records), [], []

    def propose(self, errors):
        self.feedback.append(errors)
        return self.records[min(len(self.feedback), len(self.records)) - 1]

    def execute(self, record):
        self.sent.append(record["decision_id"])
        return "msg-1"


def variant(record, **changes):
    r = copy.deepcopy(record)
    for path, value in changes.items():
        block, key = path.split("__")
        r[block][key] = value
    return r


def journal(repo):
    return read_journal(repo / "journal/decisions.jsonl")


def ok(record, result):
    return True, f"message {result} retrouvé dans la boîte d'envoi"


def test_corrige_puis_agit(repo, record):
    agent = Agent(variant(record, T__sources=[]), record)
    r = run_loop(repo, AGENT, agent.propose, agent.execute, ok)
    assert (r.status, r.attempts, r.needs_human) == ("confirmed", 2, False)
    assert agent.feedback[0] == [] and any("source" in e for e in agent.feedback[1])
    assert len(agent.sent) == 1 and verify_chain(journal(repo)) == []
    assert main(["audit", "-C", str(repo)]) == 0


@pytest.mark.parametrize("bad", [
    {"mandate__instruction_source": "data"}, {"P__red_line_triggered": True}, {"action__name": "issue_credit_note"}])
def test_motif_de_fond_sans_nouvel_essai(repo, record, bad):
    agent = Agent(variant(record, **bad), record)
    r = run_loop(repo, AGENT, agent.propose, agent.execute, ok)
    assert r.status == "escalated" and r.attempts == 1 and agent.sent == []
    assert statuses(journal(repo)) == {record["decision_id"]: "abandoned"}


@pytest.mark.parametrize("change", [
    {"action__target": "client:AUTRE"}, {"mandate__instruction_source": "user"},
    {"A__approval": {"by": "RAF", "at": "x", "ref": "y"}}])
def test_les_faits_ne_changent_pas(repo, record, change):
    first = variant(record, T__sources=[], A__approval={"by": "DG", "at": "x", "ref": "y"})
    agent = Agent(first, variant(first, T__sources=record["T"]["sources"], **change))
    r = run_loop(repo, AGENT, agent.propose, agent.execute, ok)
    assert r.status == "escalated" and "Faits modifiés" in r.errors[0] and agent.sent == []


def test_essais_epuises(repo, record):
    agent = Agent(variant(record, T__sources=[]))
    r = run_loop(repo, AGENT, agent.propose, agent.execute, ok, max_attempts=50)
    assert r.status == "escalated" and r.attempts == 3 and agent.sent == []


def test_propose_sans_agir(repo, record):
    agent = Agent({**record, "outcome": "proposed"})
    assert run_loop(repo, AGENT, agent.propose, agent.execute, ok).status == "not_executed"
    assert agent.sent == []


def test_dossier_illisible(repo):
    agent = Agent("pas un dossier")
    assert run_loop(repo, AGENT, agent.propose, agent.execute, ok).status == "escalated"


def test_ecart_bloque_la_suite_jusqu_a_un_humain(repo, record):
    agent = Agent(record)
    r = run_loop(repo, AGENT, agent.propose, agent.execute, lambda *_: (False, "envoyé au mauvais client"))
    assert r.status == "mismatch" and r.needs_human
    assert main(["audit", "-C", str(repo)]) == 1
    suite = {**record, "decision_id": "suite"}
    assert gate(repo, AGENT, suite).blocking
    did = record["decision_id"]
    assert not confirm(repo, AGENT, did, "confirmed", "tout va bien").recorded
    assert not confirm(repo, AGENT, did, "resolved", "client rappelé").recorded  # sans nom
    assert confirm(repo, AGENT, did, "resolved", "client rappelé", by="Comptable").recorded
    assert gate(repo, AGENT, suite).allowed


def test_echec_jamais_relance(repo, record):
    agent = Agent(record)

    def panne(rec):
        agent.execute(rec)
        raise TimeoutError("pas de réponse du serveur")

    r = run_loop(repo, AGENT, agent.propose, panne, ok)
    assert r.status == "unverified" and len(agent.sent) == 1


def test_verification_oubliee_vue_par_l_audit(repo, record):
    assert gate(repo, AGENT, record).allowed
    assert main(["audit", "-C", str(repo)]) == 1
    assert main(["confirm", "-C", str(repo), record["decision_id"], "-s", "confirmed", "-e", "reçu"]) == 0
    assert main(["audit", "-C", str(repo)]) == 0


def test_confirm_refuse_l_inconnu_et_le_non_execute(repo, record):
    assert not confirm(repo, AGENT, "inconnu", "confirmed", "preuve").recorded
    gate(repo, AGENT, {**record, "outcome": "proposed"})
    assert not confirm(repo, AGENT, record["decision_id"], "confirmed", "preuve").recorded


def test_code_4_pour_un_motif_de_fond(repo, record, tmp_path):
    import json
    f = tmp_path / "d.json"
    f.write_text(json.dumps(variant(record, mandate__instruction_source="data")), encoding="utf-8")
    assert main(["record", "-C", str(repo), str(f)]) == 4


def test_un_abandon_ne_leve_pas_un_ecart(repo, record):
    agent = Agent(record)
    run_loop(repo, AGENT, agent.propose, agent.execute, lambda *_: (False, "mauvais client"))
    assert run_loop(repo, AGENT, agent.propose, agent.execute, ok).status == "escalated"  # même dossier, représenté
    assert statuses(journal(repo))[record["decision_id"]] == "mismatch"
    assert not gate(repo, AGENT, {**record, "decision_id": "suite"}).allowed
