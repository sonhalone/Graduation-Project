from sqlalchemy import BigInteger, Boolean, Float, ForeignKey, Integer, SmallInteger
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.database.connection import Base


class Telemetry(Base):
    __tablename__ = "telemetry"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    lap_id: Mapped[int] = mapped_column(Integer, ForeignKey("laps.id", ondelete="CASCADE"), nullable=False)
    time_ms: Mapped[int] = mapped_column(Integer, nullable=False)
    distance_m: Mapped[float] = mapped_column(Float, nullable=False)
    speed_kmh: Mapped[float | None] = mapped_column(Float)
    throttle_pct: Mapped[float | None] = mapped_column(Float)
    brake: Mapped[bool | None] = mapped_column(Boolean)
    gear: Mapped[int | None] = mapped_column(SmallInteger)
    rpm: Mapped[int | None] = mapped_column(Integer)
    drs: Mapped[bool | None] = mapped_column(Boolean)
    x_pos: Mapped[float | None] = mapped_column(Float)
    y_pos: Mapped[float | None] = mapped_column(Float)

    # Relationships
    lap: Mapped["Lap"] = relationship("Lap", back_populates="telemetry")
