import pytest
from conftest import AGENT, EXAMPLE

from phylax.decisions import check_record
from phylax.validation import load_agent

META = load_agent(EXAMPLE, AGENT)


def test_dossier_de_reference(record):
    assert check_record(record, META) == ([], [])


@pytest.mark.parametrize("mutate, expected", [
    (lambda r: r.pop("O"), "rubrique O"),
    (lambda r: (r["action"].update(name="send_formal_notice"), r["A"].update(gate="required")), "exige une approbation"),
    (lambda r: (r["action"].update(name="send_formal_notice"),
                r["A"].update(gate="required", approval={"by": "RAF"})), "exige une approbation"),
    (lambda r: r["action"].update(name="issue_credit_note"), "scopes.deny"),
    (lambda r: r["action"].update(name="action_inconnue"), "ni dans les scopes"),
    (lambda r: r["P"].update(red_line_triggered=True), "Ligne rouge"),
    (lambda r: r["mandate"].update(instruction_source="data"), "injection"),
    (lambda r: r["T"].update(sources=[]), "Aucune source"),
    (lambda r: r["T"].update(explanation="ok"), "trop courte"),
    (lambda r: r["O"].update(factors_used=["raison sociale"]), "à la fois"),
    (lambda r: r.update(agent_id="autre-agent"), "agent_id"),
    (lambda r: r["action"].update(consequential=False), "non conséquente"),
    (lambda r: r["A"].update(gate="none"), "différente de la porte déclarée"),
    (lambda r: r.update(outcome="peut-être"), "Schéma"),
    (lambda r: r.pop("mandate"), "champ manquant"),
    (lambda r: r.update(O="texte"), "type attendu"),
])
def test_dossier_refuse(record, mutate, expected):
    mutate(record)
    errors, _ = check_record(record, META)
    assert any(expected in e for e in errors), errors


def test_deny_applique_meme_sans_allow(record):
    meta = {**META, "platon": {**META["platon"], "identity": {"scopes": {"allow": [], "deny": ["send_reminder_2"]}}}}
    assert any("scopes.deny" in e for e in check_record(record, meta)[0])


def test_attribut_protege_signale(record):
    record["O"]["factors_used"].append("consonance du nom")
    assert any("attribut protégé" in w for w in check_record(record, META)[1])
