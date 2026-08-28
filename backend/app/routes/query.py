from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.agent_response import AgentResponse
from app.models.consensus import ConsensusResult
from app.models.evaluation import Evaluation
from app.models.query import Query
from app.schemas.query import QueryRequest
from app.services.baseline import run_single_llm
from app.services.swarm import execute_swarm

router = APIRouter(prefix="/api", tags=["query"])


@router.post("/query")
async def run_query(payload: QueryRequest, db: Session = Depends(get_db)):
    try:
        return await execute_swarm(db, payload.query.strip())
    except Exception as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(exc))


@router.post("/baseline")
async def run_baseline(payload: QueryRequest):
    """Run one general-purpose LLM call for experimental comparison."""
    try:
        return await run_single_llm(payload.query.strip())
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/query/{query_id}")
def get_query(query_id: int, db: Session = Depends(get_db)):
    query = db.get(Query, query_id)

    if not query:
        raise HTTPException(status_code=404, detail="Query not found.")

    agents = db.query(AgentResponse).filter(
        AgentResponse.query_id == query_id
    ).all()

    evaluations = db.query(Evaluation).filter(
        Evaluation.query_id == query_id
    ).all()

    consensus = db.query(ConsensusResult).filter(
        ConsensusResult.query_id == query_id
    ).first()

    eval_map = {
        e.agent_name: {
            "correctness": e.correctness,
            "relevance": e.relevance,
            "completeness": e.completeness,
            "consistency": e.consistency,
            "clarity": e.clarity,
            "overall_score": e.overall_score,
            "issues": e.issues,
            "recommendation": e.recommendation,
        }
        for e in evaluations
    }

    return {
        "query_id": query.id,
        "query": query.query_text,
        "category": query.query_category,
        "agents": [
            {
                "agent_name": a.agent_name,
                "response": a.response,
                "response_time": a.response_time,
                "score": eval_map.get(a.agent_name, {}).get("overall_score"),
                "evaluation": eval_map.get(a.agent_name),
            }
            for a in agents
        ],
        "consensus": (
            {
                "score": consensus.consensus_score,
                "verifier_confidence": consensus.verifier_confidence,
                "selected_agent": consensus.selected_agent,
            }
            if consensus
            else None
        ),
        "final_response": consensus.final_response if consensus else None,
        "processing_time": consensus.processing_time if consensus else None,
        "created_at": query.created_at,
    }


@router.get("/history")
def history(limit: int = 20, db: Session = Depends(get_db)):
    limit = max(1, min(limit, 100))

    rows = (
        db.query(Query)
        .order_by(Query.created_at.desc())
        .limit(limit)
        .all()
    )

    return [
        {
            "id": q.id,
            "query": q.query_text,
            "category": q.query_category,
            "created_at": q.created_at,
            "final_response": q.consensus.final_response if q.consensus else None,
            "consensus_score": q.consensus.consensus_score if q.consensus else None,
        }
        for q in rows
    ]
