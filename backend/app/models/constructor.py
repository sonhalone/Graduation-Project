from datetime import datetime
from sqlalchemy import Boolean, DateTime, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.database.connection import Base


class Constructor(Base):
    __tablename__ = "constructors"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    short_name: Mapped[str | None] = mapped_column(String(30))
    nationality: Mapped[str | None] = mapped_column(String(50))
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    # Relationships
    drivers: Mapped[list["Driver"]] = relationship("Driver", back_populates="constructor")
    race_results: Mapped[list["RaceResult"]] = relationship("RaceResult", back_populates="constructor")
    qualifying_results: Mapped[list["QualifyingResult"]] = relationship("QualifyingResult", back_populates="constructor")
    standings: Mapped[list["ConstructorStanding"]] = relationship("ConstructorStanding", back_populates="constructor")
