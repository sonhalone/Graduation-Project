from datetime import datetime
from sqlalchemy import DateTime, ForeignKey, Integer, String, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.database.connection import Base


class Simulation(Base):
    __tablename__ = "simulations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[str | None] = mapped_column(String(100))
    session_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("sessions.id"))
    driver_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("drivers.id"))
    strategy_type: Mapped[str] = mapped_column(String(20), nullable=False)  # ONE_STOP/TWO_STOP/THREE_STOP
    parameters: Mapped[dict] = mapped_column(JSONB, nullable=False)
    result: Mapped[dict] = mapped_column(JSONB, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    # Relationships
    session: Mapped["Session"] = relationship("Session", back_populates="simulations")
    driver: Mapped["Driver"] = relationship("Driver", back_populates="simulations")
