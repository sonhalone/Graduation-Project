from datetime import date, datetime
from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.database.connection import Base


class Driver(Base):
    __tablename__ = "drivers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    driver_code: Mapped[str] = mapped_column(String(3), nullable=False, unique=True)
    full_name: Mapped[str] = mapped_column(String(100), nullable=False)
    nationality: Mapped[str | None] = mapped_column(String(50))
    date_of_birth: Mapped[date | None] = mapped_column(Date)
    constructor_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("constructors.id"))
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    # Relationships
    constructor: Mapped["Constructor"] = relationship("Constructor", back_populates="drivers")
    laps: Mapped[list["Lap"]] = relationship("Lap", back_populates="driver")
    pit_stops: Mapped[list["PitStop"]] = relationship("PitStop", back_populates="driver")
    race_results: Mapped[list["RaceResult"]] = relationship("RaceResult", back_populates="driver")
    qualifying_results: Mapped[list["QualifyingResult"]] = relationship("QualifyingResult", back_populates="driver")
    standings: Mapped[list["DriverStanding"]] = relationship("DriverStanding", back_populates="driver")
    simulations: Mapped[list["Simulation"]] = relationship("Simulation", back_populates="driver")
