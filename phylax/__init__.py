# SPDX-License-Identifier: Apache-2.0
"""Phylax : déclarer, valider et auditer des agents IA selon le cadre P.L.A.T.O.N."""
__version__ = "0.6.0"

from .journal import Verdict, gate  # noqa: E402
from .validation import PhylaxError  # noqa: E402

__all__ = ["PhylaxError", "Verdict", "gate", "__version__"]
