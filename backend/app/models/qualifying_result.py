from datetime import datetime
from sqlalchemy import DateTime, Float, ForeignKey, Integer, SmallInteger, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.database.connection import Base


class QualifyingResult(Base):
    __tablename__ = "qualifying_results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    session_id: Mapped[int] = mapped_column(Integer, ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False)
    driver_id: Mapped[int] = mapped_column(Integer, ForeignKey("drivers.id"), nullable=False)
    constructor_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("constructors.id"))
    position: Mapped[int | None] = mapped_column(SmallInteger)
    q1_time_s: Mapped[float | None] = mapped_column(Float)
    q2_time_s: Mapped[float | None] = mapped_column(Float)
    q3_time_s: Mapped[float | None] = mapped_column(Float)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    # Relationships
    session: Mapped["Session"] = relationship("Session", back_populates="qualifying_results")
    driver: Mapped["Driver"] = relationship("Driver", back_populates="qualifying_results")
    constructor: Mapped["Constructor"] = relationship("Constructor", back_populates="qualifying_results")
