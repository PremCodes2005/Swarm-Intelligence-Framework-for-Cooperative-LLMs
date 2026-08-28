from datetime import datetime, timezone

from sqlalchemy import DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Query(Base):
    __tablename__ = "queries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    query_text: Mapped[str] = mapped_column(Text, nullable=False)
    query_category: Mapped[str] = mapped_column(String(80), default="general")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    agent_responses = relationship(
        "AgentResponse",
        back_populates="query",
        cascade="all, delete-orphan",
    )
    evaluations = relationship(
        "Evaluation",
        back_populates="query",
        cascade="all, delete-orphan",
    )
    consensus = relationship(
        "ConsensusResult",
        back_populates="query",
        uselist=False,
        cascade="all, delete-orphan",
    )
    feedback = relationship(
        "Feedback",
        back_populates="query",
        cascade="all, delete-orphan",
    )
