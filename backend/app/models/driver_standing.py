from datetime import datetime
from sqlalchemy import DateTime, Float, ForeignKey, Integer, SmallInteger, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.database.connection import Base


class DriverStanding(Base):
    __tablename__ = "driver_standings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    year: Mapped[int] = mapped_column(Integer, nullable=False)
    round_number: Mapped[int] = mapped_column(Integer, nullable=False)
    driver_id: Mapped[int] = mapped_column(Integer, ForeignKey("drivers.id"), nullable=False)
    position: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    points: Mapped[float] = mapped_column(Float, nullable=False)
    wins: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    # Relationships
    driver: Mapped["Driver"] = relationship("Driver", back_populates="standings")
