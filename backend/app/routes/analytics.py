from collections import Counter
from datetime import datetime, timezone, timedelta

import numpy as np
import pandas as pd
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.agent_response import AgentResponse
from app.models.consensus import ConsensusResult
from app.models.evaluation import Evaluation
from app.models.feedback import Feedback
from app.models.query import Query

router = APIRouter(prefix="/api", tags=["analytics"])


@router.get("/analytics")
def analytics(db: Session = Depends(get_db)):
    queries = db.query(Query).all()
    responses = db.query(AgentResponse).all()
    evaluations = db.query(Evaluation).all()
    consensus = db.query(ConsensusResult).all()
    feedback = db.query(Feedback).all()

    avg_response_time = (
        float(np.mean([x.response_time for x in responses]))
        if responses
        else 0.0
    )

    avg_agent_score = (
        float(np.mean([x.overall_score for x in evaluations]))
        if evaluations
        else 0.0
    )

    avg_consensus = (
        float(np.mean([x.consensus_score for x in consensus]))
        if consensus
        else 0.0
    )

    helpful = sum(1 for f in feedback if f.rating == 1)
    not_helpful = sum(1 for f in feedback if f.rating == 0)

    agent_stats = []
    by_agent = {}

    for evaluation in evaluations:
        by_agent.setdefault(evaluation.agent_name, []).append(evaluation)

    for agent_name, rows in by_agent.items():
        agent_stats.append(
            {
                "agent": agent_name,
                "average_score": round(
                    float(np.mean([r.overall_score for r in rows])), 4
                ),
                "evaluations": len(rows),
            }
        )

    category_counter = Counter(q.query_category for q in queries)

    trend = []
    for c in sorted(consensus, key=lambda x: x.created_at):
        trend.append(
            {
                "date": c.created_at.strftime("%Y-%m-%d"),
                "score": round(c.consensus_score, 4),
            }
        )

    return {
        "summary": {
            "total_queries": len(queries),
            "total_agent_responses": len(responses),
            "average_response_time": round(avg_response_time, 4),
            "average_agent_score": round(avg_agent_score, 4),
            "average_consensus_score": round(avg_consensus, 4),
            "helpful_feedback": helpful,
            "not_helpful_feedback": not_helpful,
        },
        "agent_stats": agent_stats,
        "categories": [
            {"category": key, "count": value}
            for key, value in category_counter.items()
        ],
        "feedback": [
            {"name": "Helpful", "value": helpful},
            {"name": "Not Helpful", "value": not_helpful},
        ],
        "trend": trend,
    }
