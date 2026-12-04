from decimal import Decimal
from typing import Any, TypedDict, cast
from uuid import UUID

from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.financing.domain.entities import (
    AmortizationSystem,
    DeclaredValues,
    ExtraAmortization,
    FinancingInputs,
    RateKind,
)
from app.modules.financing.infrastructure.models import FinancingScenarioModel
from app.shared.database import SqlAlchemyUnitOfWork
from app.shared.timestamps import utcnow


class ExtraAmortizationRecord(TypedDict):
    month: int
    amount: str


class FinancingInputsRecord(TypedDict):
    principal: str
    annual_rate_percent: str
    rate_kind: str
    term_months: int
    system: str
    monthly_fee: str
    upfront_fees: str
    extra_amortizations: list[ExtraAmortizationRecord]
    declared_installment: str | None
    declared_cet_annual_percent: str | None


def _opt(value: Decimal | None) -> str | None:
    return None if value is None else str(value)


def _opt_decimal(value: str | None) -> Decimal | None:
    return None if value is None else Decimal(value)


def inputs_to_dict(inputs: FinancingInputs) -> FinancingInputsRecord:
    return {
        "principal": str(inputs.principal),
        "annual_rate_percent": str(inputs.annual_rate_percent),
        "rate_kind": inputs.rate_kind.value,
        "term_months": inputs.term_months,
        "system": inputs.system.value,
        "monthly_fee": str(inputs.monthly_fee),
        "upfront_fees": str(inputs.upfront_fees),
        "extra_amortizations": [
            {"month": e.month, "amount": str(e.amount)} for e in inputs.extra_amortizations
        ],
        "declared_installment": _opt(inputs.declared.installment),
        "declared_cet_annual_percent": _opt(inputs.declared.cet_annual_percent),
    }


def inputs_from_dict(data: FinancingInputsRecord) -> FinancingInputs:
    return FinancingInputs(
        principal=Decimal(data["principal"]),
        annual_rate_percent=Decimal(data["annual_rate_percent"]),
        rate_kind=RateKind(data["rate_kind"]),
        term_months=int(data["term_months"]),
        system=AmortizationSystem(data["system"]),
        monthly_fee=Decimal(data["monthly_fee"]),
        upfront_fees=Decimal(data["upfront_fees"]),
        extra_amortizations=tuple(
            ExtraAmortization(month=int(e["month"]), amount=Decimal(e["amount"]))
            for e in data["extra_amortizations"]
        ),
        declared=DeclaredValues(
            installment=_opt_decimal(data["declared_installment"]),
            cet_annual_percent=_opt_decimal(data["declared_cet_annual_percent"]),
        ),
    )


class SqlAlchemyFinancingScenarioRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get(self, analysis_id: UUID) -> FinancingInputs | None:
        model = await self._session.get(FinancingScenarioModel, analysis_id)
        return inputs_from_dict(cast(FinancingInputsRecord, model.inputs)) if model else None

    async def upsert(self, analysis_id: UUID, inputs: FinancingInputs) -> None:
        model = await self._session.get(FinancingScenarioModel, analysis_id)
        payload = cast(dict[str, Any], inputs_to_dict(inputs))
        if model is None:
            self._session.add(
                FinancingScenarioModel(analysis_id=analysis_id, inputs=payload, updated_at=utcnow())
            )
        else:
            model.inputs = payload
            model.updated_at = utcnow()

    async def delete(self, analysis_id: UUID) -> bool:
        existing = await self._session.get(FinancingScenarioModel, analysis_id)
        if existing is None:
            return False
        await self._session.execute(
            delete(FinancingScenarioModel).where(FinancingScenarioModel.analysis_id == analysis_id)
        )
        await self._session.flush()
        return True


class SqlAlchemyFinancingUnitOfWork(SqlAlchemyUnitOfWork):
    scenarios: SqlAlchemyFinancingScenarioRepository

    def _init_repositories(self) -> None:
        self.scenarios = SqlAlchemyFinancingScenarioRepository(self.session)
