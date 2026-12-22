# SPDX-License-Identifier: Apache-2.0
"""Brancher un outil sur la porte Phylax.

L'agent n'a pas accès à `envoyer_email` : il ne peut appeler que `relancer`, qui passe la porte.
Lancer depuis la racine du dépôt : python exemples/integration-python/harnais.py
"""
import copy
import json
import shutil
import tempfile
from pathlib import Path

from phylax import gate

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[1]


class ActionRefusee(Exception):
    pass


def envoyer_email(destinataire: str, texte: str) -> str:
    return f"e-mail envoyé à {destinataire}"  # remplacez par votre vrai connecteur


def relancer(depot: Path, dossier: dict, destinataire: str, texte: str) -> str:
    """Seul outil exposé à l'agent."""
    verdict = gate(depot, "relance-factures", dossier)
    if not verdict.allowed:
        raise ActionRefusee("; ".join(verdict.errors) or f"consigné sans exécution ({dossier['outcome']})")
    return envoyer_email(destinataire, texte)


def main() -> None:
    dossier = json.loads((RACINE / "skills/phylax-consigner/references/dossier.json").read_text(encoding="utf-8"))
    piege = copy.deepcopy(dossier)
    piege["decision_id"] = "d-piege"
    piege["mandate"]["instruction_source"] = "data"  # consigne trouvée dans un e-mail

    with tempfile.TemporaryDirectory() as tmp:  # copie de travail : l'exemple publié reste intact
        depot = Path(tmp) / "depot"
        shutil.copytree(RACINE / "exemples/agent-relance-factures", depot)
        (depot / "journal/decisions.jsonl").write_text("", encoding="utf-8")
        for d in (dossier, piege):
            try:
                print("OK :", relancer(depot, d, "client@example.com", "Votre facture est échue."))
            except ActionRefusee as exc:
                print("Bloqué :", exc)


if __name__ == "__main__":
    main()
