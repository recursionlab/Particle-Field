"""
kernel package — ΞKernel: Recursive Intelligence Expansion core.
Based on RIEM ΞKernel.py with SymbolGraph, TripleGraph, Wolf/Lamb Loop, dual-pass synthesis.
"""

from .kernel import CycleResult, SymbolGraph, TripleGraph, TripleSpec, WolfLambLoop, XiKernel

__all__ = [
    "XiKernel",
    "SymbolGraph",
    "TripleGraph",
    "WolfLambLoop",
    "TripleSpec",
    "CycleResult",
]
