"""Higher-level reasoning helpers that combine symbolic and analogical modes."""

from .transparent import (
    AnalogicalContribution,
    QueryAnswer,
    QueryResult,
    RuleTrace,
    TransparentAnalogicalReasoner,
    build_family_reasoner,
)

__all__ = [
    "AnalogicalContribution",
    "QueryAnswer",
    "QueryResult",
    "RuleTrace",
    "TransparentAnalogicalReasoner",
    "build_family_reasoner",
]
