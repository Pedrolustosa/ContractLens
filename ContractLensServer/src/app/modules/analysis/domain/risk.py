import re
from dataclasses import dataclass
from enum import StrEnum

from app.shared.utils import normalize_text


class RiskLevel(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

    @property
    def rank(self) -> int:
        return {RiskLevel.LOW: 0, RiskLevel.MEDIUM: 1, RiskLevel.HIGH: 2}[self]


@dataclass(frozen=True, slots=True)
class RiskRule:
    """Regra determinística aplicada sobre o trecho (texto sem acentos, minúsculo)."""

    pattern: str
    level: RiskLevel
    reason: str


@dataclass(frozen=True, slots=True)
class RiskAssessment:
    level: RiskLevel
    reason: str


DEFAULT_LOW_REASON = "Nenhum ponto de atenção evidente neste trecho."


def assess_risk(
    rules: tuple[RiskRule, ...],
    quote: str,
    proposed_level: RiskLevel,
    proposed_reason: str,
) -> RiskAssessment:
    """Combina o risco proposto pelo LLM com as regras da configuração: vale o maior nível."""
    text = normalize_text(quote)
    matches = [rule for rule in rules if re.search(rule.pattern, text)]
    strongest = max(matches, key=lambda rule: rule.level.rank, default=None)

    if strongest is not None and strongest.level.rank > proposed_level.rank:
        return RiskAssessment(strongest.level, strongest.reason)

    reason = proposed_reason.strip()
    if not reason and strongest is not None and strongest.level == proposed_level:
        reason = strongest.reason
    if not reason:
        reason = DEFAULT_LOW_REASON if proposed_level == RiskLevel.LOW else "Revise este trecho."
    return RiskAssessment(proposed_level, reason)
