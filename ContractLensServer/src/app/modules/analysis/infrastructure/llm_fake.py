"""Adapter fake e determinístico do LLM: heurísticas por palavra-chave e regex.

Permite rodar o fluxo completo sem chave de API e serve de base para os testes.
"""

import re
from collections.abc import Sequence

from app.modules.analysis.application.dtos import (
    ChunkRef,
    ExtractedClause,
    ExtractedFigure,
    ExtractionResult,
    SummaryResult,
    TextPart,
    TypeDetection,
)
from app.modules.analysis.domain.contract_types import (
    CONTRACT_TYPE_CONFIGS,
    ClauseSpec,
    ContractType,
    FigureSpec,
    get_config,
)
from app.modules.analysis.domain.entities import Clause
from app.modules.analysis.domain.risk import RiskLevel
from app.shared.utils import normalize_text

_MONEY = r"R\$\s*([\d.]+,\d{2})"
_PERCENT_YEAR = r"(\d{1,3}(?:[.,]\d{1,4})?)\s*%\s*(?:a\.\s?a\.?|ao\s+ano)"

_FIGURE_PATTERNS: dict[str, tuple[re.Pattern[str], str]] = {
    "principal": (
        re.compile(
            r"(?:valor\s+(?:do\s+)?(?:financiad\w*|financiamento|empr[eé]stimo|principal|do\s+cr[eé]dito))"
            r"[^R\d]{0,60}" + _MONEY,
            re.IGNORECASE,
        ),
        "money",
    ),
    "nominal_rate_annual": (
        re.compile(r"taxa\s+(?:de\s+juros\s+)?nominal[^%\d]{0,60}" + _PERCENT_YEAR, re.IGNORECASE),
        "percent",
    ),
    "effective_rate_annual": (
        re.compile(r"taxa\s+(?:de\s+juros\s+)?efetiva[^%\d]{0,60}" + _PERCENT_YEAR, re.IGNORECASE),
        "percent",
    ),
    "cet_annual": (
        re.compile(
            r"(?:\bCET\b|custo\s+efetivo\s+total)[^%\d]{0,60}" + _PERCENT_YEAR, re.IGNORECASE
        ),
        "percent",
    ),
    "term_months": (
        re.compile(
            r"(\d{1,3})\s*(?:\(\w+(?:\s\w+)*\)\s*)?(?:parcelas|presta[cç][oõ]es|meses)",
            re.IGNORECASE,
        ),
        "integer",
    ),
    "installment": (
        re.compile(r"(?:parcela|presta[cç][aã]o)[^R\d]{0,60}" + _MONEY, re.IGNORECASE),
        "money",
    ),
}
_SAC = re.compile(r"\bSAC\b|amortiza[cç][aã]o\s+constante", re.IGNORECASE)
_PRICE = re.compile(r"\bPrice\b|sistema\s+franc[eê]s", re.IGNORECASE)
_VALUE_PATTERN = re.compile(r"R\$\s*[\d.]+,\d{2}|\d+(?:,\d+)?\s*%|\d+\s*(?:meses|dias|anos)")


def parse_br_number(text: str) -> str:
    """'850.000,00' -> '850000.00'; '9,5' -> '9.5'."""
    return text.replace(".", "").replace(",", ".")


def _has_keyword(text: str, keyword: str) -> bool:
    suffix = r"\b" if len(keyword.strip()) <= 4 else ""
    return re.search(rf"\b{re.escape(keyword.strip())}{suffix}", text) is not None


def _sentences(text: str) -> list[str]:
    flat = " ".join(text.split())
    return [s.strip() for s in re.split(r"(?<=[.;])\s+", flat) if s.strip()]


def _pick_quote(chunk: ChunkRef, spec: ClauseSpec) -> str | None:
    sentences = _sentences(chunk.text)
    for index, sentence in enumerate(sentences):
        if any(_has_keyword(normalize_text(sentence), keyword) for keyword in spec.keywords):
            quote = sentence
            if len(quote) < 40 and index + 1 < len(sentences):
                quote = f"{quote} {sentences[index + 1]}"
            return quote[:500]
    return None


def _shorten(text: str, limit: int = 160) -> str:
    return text if len(text) <= limit else text[: limit - 1].rstrip() + "…"


class FakeLLMGateway:
    @property
    def prompt_version(self) -> str:
        return "fake"

    async def detect_contract_type(self, sample: str) -> TypeDetection:
        text = normalize_text(sample)
        scores = {
            contract_type: sum(
                len(re.findall(rf"\b{re.escape(k)}", text)) for k in cfg.detection_keywords
            )
            for contract_type, cfg in CONTRACT_TYPE_CONFIGS.items()
        }
        best = max(scores, key=lambda t: scores[t])
        total = sum(scores.values())
        if total == 0:
            return TypeDetection(
                contract_type=ContractType.UNKNOWN, confidence=0.0, reason="Sem palavras-chave."
            )
        return TypeDetection(
            contract_type=best,
            confidence=round(scores[best] / total, 2),
            reason=f"Palavras-chave de {CONTRACT_TYPE_CONFIGS[best].label.lower()} encontradas.",
        )

    async def extract(
        self,
        contract_type: ContractType,
        part: TextPart,
        clause_specs: Sequence[ClauseSpec],
        figure_specs: Sequence[FigureSpec],
    ) -> ExtractionResult:
        clauses: list[ExtractedClause] = []
        for spec in clause_specs:
            for chunk in part.chunks:
                quote = _pick_quote(chunk, spec)
                if quote is None:
                    continue
                clauses.append(
                    ExtractedClause(
                        key=spec.key,
                        quote=quote,
                        chunk_ids=[chunk.id],
                        plain_summary=f"{spec.label}: {_shorten(quote)}",
                        risk=spec.default_risk,
                        values=self._values(quote),
                    )
                )
                break
        figures = self._figures(part, {spec.key for spec in figure_specs})
        return ExtractionResult(clauses=clauses, figures=figures)

    @staticmethod
    def _values(quote: str) -> dict[str, str]:
        found = _VALUE_PATTERN.findall(quote)
        return {"valores": "; ".join(found)} if found else {}

    @staticmethod
    def _figures(part: TextPart, allowed: set[str]) -> list[ExtractedFigure]:
        figures: list[ExtractedFigure] = []
        found: set[str] = set()
        for chunk in part.chunks:
            text = " ".join(chunk.text.split())
            for key, (pattern, kind) in _FIGURE_PATTERNS.items():
                if key not in allowed or key in found:
                    continue
                match = pattern.search(text)
                if match is None:
                    continue
                raw = match.group(1)
                value = raw if kind == "integer" else parse_br_number(raw)
                figures.append(
                    ExtractedFigure(
                        key=key, value=value, raw_text=match.group(0), chunk_ids=[chunk.id]
                    )
                )
                found.add(key)
            if "amortization_system" in allowed and "amortization_system" not in found:
                system = "sac" if _SAC.search(text) else "price" if _PRICE.search(text) else None
                if system:
                    figures.append(
                        ExtractedFigure(
                            key="amortization_system",
                            value=system,
                            raw_text=(_SAC if system == "sac" else _PRICE).search(text).group(0),  # type: ignore[union-attr]
                            chunk_ids=[chunk.id],
                        )
                    )
                    found.add("amortization_system")
        return figures

    async def summarize(
        self, contract_type: ContractType, clauses: Sequence[Clause]
    ) -> SummaryResult:
        label = get_config(contract_type).label.lower()
        high = [c for c in clauses if c.risk == RiskLevel.HIGH]
        medium = [c for c in clauses if c.risk == RiskLevel.MEDIUM]
        lines = [
            f"Contrato de **{label}** com {len(clauses)} cláusulas identificadas: "
            f"{len(high)} de risco alto, {len(medium)} de risco médio.",
        ]
        attention = [*high, *medium][:4]
        if attention:
            lines.append("")
            lines.append("Pontos de atenção:")
            lines.extend(f"- **{c.title}**: {c.risk_reason}" for c in attention)
        lines.append("")
        lines.append(
            "_Resumo gerado em modo de demonstração. Ele é apoio à leitura e não substitui a "
            "orientação de um advogado ou consultor financeiro._"
        )
        return SummaryResult(summary="\n".join(lines))
