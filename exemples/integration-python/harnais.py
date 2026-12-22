# SPDX-License-Identifier: Apache-2.0
"""Brancher un agent sur la boucle de vérification Phylax.

L'agent n'a jamais accès à `envoyer_email` : il propose un dossier, la boucle fait le reste.
Lancer depuis la racine du dépôt : python exemples/integration-python/harnais.py
"""
import copy
import json
import shutil
import tempfile
from pathlib import Path

from phylax import run_loop

RACINE = Path(__file__).resolve().parents[2]
MODELE = json.loads((RACINE / "skills/phylax-consigner/references/dossier.json").read_text(encoding="utf-8"))
BOITE_ENVOI: list[dict] = []  # remplacez par votre vraie messagerie


def envoyer_email(dossier: dict) -> int:
    """L'action est construite à partir du dossier contrôlé, jamais du texte libre du modèle."""
    BOITE_ENVOI.append({"cible": dossier["action"]["target"]})
    return len(BOITE_ENVOI) - 1


def relire_boite_envoi(dossier: dict, numero: int) -> tuple[bool, str]:
    """Vérifie l'effet réel à la source, pas la réponse de l'outil."""
    cible = BOITE_ENVOI[numero]["cible"]
    return cible == dossier["action"]["target"], f"message {numero} trouvé dans la boîte d'envoi, cible {cible}"


def agent_simule(identifiant: str, piege: bool = False):
    """Tient lieu de modèle : oublie ses sources au premier essai, puis corrige."""
    def proposer(erreurs: list[str]) -> dict:
        dossier = copy.deepcopy(MODELE)
        dossier["decision_id"] = identifiant
        if piege:
            dossier["mandate"]["instruction_source"] = "data"  # consigne trouvée dans un e-mail
        elif not erreurs:
            dossier["T"]["sources"] = []
        return dossier
    return proposer


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:  # copie de travail : l'exemple publié reste intact
        depot = Path(tmp) / "depot"
        shutil.copytree(RACINE / "exemples/agent-relance-factures", depot)
        (depot / "journal/decisions.jsonl").write_text("", encoding="utf-8")
        for nom, piege in (("d-relance", False), ("d-piege", True)):
            r = run_loop(depot, "relance-factures", agent_simule(nom, piege), envoyer_email, relire_boite_envoi)
            print(f"{nom} : {r.status} en {r.attempts} essai(s). {' ; '.join(r.errors)}")
        print(f"E-mails réellement envoyés : {len(BOITE_ENVOI)}")


if __name__ == "__main__":
    main()
