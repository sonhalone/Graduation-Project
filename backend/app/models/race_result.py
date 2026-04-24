from datetime import datetime
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, SmallInteger, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.database.connection import Base


class RaceResult(Base):
    __tablename__ = "race_results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    session_id: Mapped[int] = mapped_column(Integer, ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False)
    driver_id: Mapped[int] = mapped_column(Integer, ForeignKey("drivers.id"), nullable=False)
    constructor_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("constructors.id"))
    position: Mapped[int | None] = mapped_column(SmallInteger)
    grid_position: Mapped[int | None] = mapped_column(SmallInteger)
    points: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    laps_completed: Mapped[int | None] = mapped_column(SmallInteger)
    status: Mapped[str | None] = mapped_column(String(50))
    fastest_lap: Mapped[bool] = mapped_column(Boolean, default=False)
    fastest_lap_time_s: Mapped[float | None] = mapped_column(Float)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    # Relationships
    session: Mapped["Session"] = relationship("Session", back_populates="race_results")
    driver: Mapped["Driver"] = relationship("Driver", back_populates="race_results")
    constructor: Mapped["Constructor"] = relationship("Constructor", back_populates="race_results")
