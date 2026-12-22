# SPDX-License-Identifier: Apache-2.0
"""Accès aux fichiers livrés avec Phylax (schémas, gabarits, skills)."""
from __future__ import annotations

from pathlib import Path


def resource_dir(name: str) -> Path:
    """Dossier installé avec le paquet, ou dossier du dépôt lors d'un usage sans installation."""
    here = Path(__file__).resolve().parent
    installed = here / f"_{name}"
    return installed if installed.is_dir() else here.parent / name
