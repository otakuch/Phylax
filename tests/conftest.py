import json
import shutil
from pathlib import Path

import pytest

EXAMPLE = Path(__file__).resolve().parents[1] / "exemples" / "agent-relance-factures"
AGENT = "relance-factures"


@pytest.fixture
def repo(tmp_path):
    """Copie de l'exemple, avec un journal vide."""
    dest = tmp_path / "repo"
    shutil.copytree(EXAMPLE, dest)
    (dest / "journal/decisions.jsonl").write_text("", encoding="utf-8")
    return dest


@pytest.fixture
def record():
    line = (EXAMPLE / "journal/decisions.jsonl").read_text(encoding="utf-8").splitlines()[0]
    r = json.loads(line)
    r.pop("chain")
    return r
