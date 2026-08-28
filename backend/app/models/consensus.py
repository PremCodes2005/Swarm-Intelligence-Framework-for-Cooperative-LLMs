from datetime import datetime, timezone

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class ConsensusResult(Base):
    __tablename__ = "consensus_results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    query_id: Mapped[int] = mapped_column(ForeignKey("queries.id"), nullable=False, unique=True)

    consensus_score: Mapped[float] = mapped_column(Float, default=0.0)
    verifier_confidence: Mapped[float] = mapped_column(Float, default=0.0)
    selected_agent: Mapped[str] = mapped_column(String(40), default="reasoner")
    final_response: Mapped[str] = mapped_column(Text, nullable=False)
    processing_time: Mapped[float] = mapped_column(Float, default=0.0)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    query = relationship("Query", back_populates="consensus")
