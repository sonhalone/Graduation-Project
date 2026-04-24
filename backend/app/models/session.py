from datetime import date, datetime
from sqlalchemy import Date, DateTime, Integer, String, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.database.connection import Base


class Session(Base):
    __tablename__ = "sessions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    year: Mapped[int] = mapped_column(Integer, nullable=False)
    round_number: Mapped[int] = mapped_column(Integer, nullable=False)
    circuit_id: Mapped[str] = mapped_column(String(50), nullable=False)
    circuit_name: Mapped[str] = mapped_column(String(100), nullable=False)
    session_type: Mapped[str] = mapped_column(String(20), nullable=False)  # FP1/FP2/FP3/Q/R
    session_date: Mapped[date] = mapped_column(Date, nullable=False)
    total_laps: Mapped[int | None] = mapped_column(Integer)
    weather: Mapped[dict | None] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    # Relationships
    laps: Mapped[list["Lap"]] = relationship("Lap", back_populates="session", cascade="all, delete-orphan")
    pit_stops: Mapped[list["PitStop"]] = relationship("PitStop", back_populates="session", cascade="all, delete-orphan")
    race_results: Mapped[list["RaceResult"]] = relationship("RaceResult", back_populates="session", cascade="all, delete-orphan")
    qualifying_results: Mapped[list["QualifyingResult"]] = relationship("QualifyingResult", back_populates="session", cascade="all, delete-orphan")
    simulations: Mapped[list["Simulation"]] = relationship("Simulation", back_populates="session")
