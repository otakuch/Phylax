# SPDX-License-Identifier: Apache-2.0
"""Phylax : déclarer, valider et auditer des agents IA selon le cadre P.L.A.T.O.N."""
__version__ = "0.7.0"

from .journal import Verdict, confirm, gate  # noqa: E402
from .loop import LoopResult, run_loop  # noqa: E402
from .validation import PhylaxError  # noqa: E402

__all__ = ["LoopResult", "PhylaxError", "Verdict", "confirm", "gate", "run_loop", "__version__"]
