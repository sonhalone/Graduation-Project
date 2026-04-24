from datetime import datetime
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.database.connection import Base


class Lap(Base):
    __tablename__ = "laps"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    session_id: Mapped[int] = mapped_column(Integer, ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False)
    driver_id: Mapped[int] = mapped_column(Integer, ForeignKey("drivers.id"), nullable=False)
    lap_number: Mapped[int] = mapped_column(Integer, nullable=False)
    lap_time_s: Mapped[float | None] = mapped_column(Float)
    sector_1_s: Mapped[float | None] = mapped_column(Float)
    sector_2_s: Mapped[float | None] = mapped_column(Float)
    sector_3_s: Mapped[float | None] = mapped_column(Float)
    tire_compound: Mapped[str] = mapped_column(String(10), nullable=False)
    tire_age_laps: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    fuel_load_kg: Mapped[float | None] = mapped_column(Float)
    is_personal_best: Mapped[bool] = mapped_column(Boolean, default=False)
    is_valid: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    # Relationships
    session: Mapped["Session"] = relationship("Session", back_populates="laps")
    driver: Mapped["Driver"] = relationship("Driver", back_populates="laps")
    telemetry: Mapped[list["Telemetry"]] = relationship("Telemetry", back_populates="lap", cascade="all, delete-orphan")
