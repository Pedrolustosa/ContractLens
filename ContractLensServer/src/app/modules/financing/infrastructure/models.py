import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import JSON, DateTime, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.shared.database import Base


class FinancingScenarioModel(Base):
    __tablename__ = "financing_scenarios"

    analysis_id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    inputs: Mapped[dict[str, Any]] = mapped_column(JSON)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
