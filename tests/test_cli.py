import json
import re

import pytest
from conftest import AGENT, EXAMPLE

from phylax.cli import main
from phylax.scaffold import available_skills
from phylax.validation import load_agent, read_front_matter, validate


def test_audit_de_l_exemple():
    assert main(["audit", "-C", str(EXAMPLE)]) == 0


@pytest.mark.parametrize("level", range(5))
def test_init_exige_des_reponses(tmp_path, level, capsys):
    assert main(["init", "mon-agent", "-C", str(tmp_path), "--level", str(level), "--ci"]) == 0
    assert (tmp_path / ".github/workflows/phylax.yml").exists()
    errors, _, info = validate(load_agent(tmp_path, "mon-agent"), tmp_path)
    assert info["missing"] == []  # tous les champs du niveau sont présents…
    assert errors and all("à compléter" in e for e in errors), errors  # …mais aucun ne passe sans réponse
    assert "__" not in "".join(p.read_text(encoding="utf-8") for p in tmp_path.rglob("*.md"))


@pytest.mark.parametrize("level", range(3))
def test_init_complete_devient_conforme(tmp_path, level):
    main(["init", "mon-agent", "-C", str(tmp_path), "--level", str(level)])
    choices = {"minimal, limited ou high": "limited", "provider, deployer…": "deployer"}
    for path in tmp_path.rglob("*.md"):
        text = path.read_text(encoding="utf-8")
        for hint, value in choices.items():
            text = text.replace(f"'À COMPLÉTER : {hint}'", value)
        path.write_text(text.replace("À COMPLÉTER", "réponse"), encoding="utf-8")
    assert main(["audit", "-C", str(tmp_path)]) == 0


def test_init_ne_remplace_rien(tmp_path):
    main(["init", "un", "-C", str(tmp_path)])
    charter = tmp_path / ".platon/charte.md"
    charter.write_text("ma charte", encoding="utf-8")
    assert main(["init", "deux", "-C", str(tmp_path)]) == 0
    assert charter.read_text(encoding="utf-8") == "ma charte"
    assert main(["init", "un", "-C", str(tmp_path)]) == 2


@pytest.mark.parametrize("bad", ["../x", "Mon Agent", "a/b", ""])
def test_init_identifiant_invalide(tmp_path, bad):
    assert main(["init", bad, "-C", str(tmp_path)]) == 2


def test_canvas_vide_refuse(repo):
    path = repo / ".platon/canvas/relance-factures.md"
    path.write_text(re.sub(r"→.*", "→", path.read_text(encoding="utf-8")), encoding="utf-8")
    assert any("laissé vide" in e for e in validate(load_agent(repo, AGENT), repo)[0])


def test_journal_hors_du_depot_refuse(repo):
    path = repo / ".ai/agents" / AGENT / "AGENT.md"
    path.write_text(path.read_text(encoding="utf-8").replace("journal/decisions.jsonl", "../ailleurs.jsonl"),
                    encoding="utf-8")
    assert any("hors du dépôt" in e for e in validate(load_agent(repo, AGENT), repo)[0])


@pytest.mark.parametrize("outcome, code", [("executed", 0), ("proposed", 3)])
def test_record_codes_de_sortie(repo, record, tmp_path, outcome, code):
    file = tmp_path / "d.json"
    file.write_text(json.dumps({**record, "outcome": outcome}), encoding="utf-8")
    assert main(["record", "-C", str(repo), str(file)]) == code
    assert main(["record", "-C", str(repo), str(file)]) == 1  # doublon
    file.write_text("pas du json", encoding="utf-8")
    assert main(["record", "-C", str(repo), str(file)]) == 2


def test_validate_json(repo, capsys):
    assert main(["validate", "-C", str(repo), "--no-fiche", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)[0]["ok"] is True


def test_skills(tmp_path):
    assert main(["skills", str(tmp_path)]) == 0
    skills = available_skills()
    assert len(skills) == 4
    for s in skills:
        meta = read_front_matter(tmp_path / s.name / "SKILL.md")
        assert meta["name"] == s.name and 0 < len(meta["description"]) <= 1024


def test_dossier_modele_de_la_skill(repo):
    model = next(s for s in available_skills() if s.name == "phylax-consigner") / "references/dossier.json"
    assert main(["record", "-C", str(repo), str(model)]) == 0
