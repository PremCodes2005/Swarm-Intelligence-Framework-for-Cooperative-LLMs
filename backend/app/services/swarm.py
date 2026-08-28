import time
from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.agents.critic import CriticAgent
from app.agents.planner import PlannerAgent
from app.agents.reasoner import ReasonerAgent
from app.agents.refiner import RefinerAgent
from app.agents.verifier import VerifierAgent
from app.models.agent_response import AgentResponse
from app.models.consensus import ConsensusResult
from app.models.evaluation import Evaluation
from app.models.query import Query
from app.services.category import classify_query
from app.services.consensus import build_consensus
from app.services.evaluator import calculate_score
from app.services.llm_client import LLMClient, parse_json_response
from app.services.synthesis import synthesize


@dataclass
class AgentRun:
    name: str
    response: str
    response_time: float


async def _timed_run(agent, query: str, context: dict | None = None) -> AgentRun:
    started = time.perf_counter()
    try:
        response = await agent.run(query, context)
    except Exception as exc:
        response = f"[Agent unavailable] {exc}"
    elapsed = time.perf_counter() - started
    return AgentRun(agent.name, response, round(elapsed, 4))


async def execute_swarm(db: Session, query_text: str) -> dict:
    overall_start = time.perf_counter()

    category = classify_query(query_text)
    query = Query(query_text=query_text, query_category=category)
    db.add(query)
    db.flush()

    client = LLMClient()

    planner = PlannerAgent(client)
    reasoner = ReasonerAgent(client)
    critic = CriticAgent(client)
    refiner = RefinerAgent(client)
    verifier = VerifierAgent(client)

    # Build a real cooperative chain: the draft follows the plan, the refiner
    # applies the critique, and the verifier evaluates the revised candidate.
    planner_run = await _timed_run(planner, query_text)
    reasoner_run = await _timed_run(
        reasoner,
        query_text,
        {"planner": planner_run.response},
    )
    critic_run = await _timed_run(
        critic,
        query_text,
        {
            "planner": planner_run.response,
            "reasoner": reasoner_run.response,
        },
    )

    refiner_run = await _timed_run(
        refiner,
        query_text,
        {
            "planner": planner_run.response,
            "reasoner": reasoner_run.response,
            "critic": critic_run.response,
        },
    )

    verifier_run = await _timed_run(
        verifier,
        query_text,
        {
            "planner": planner_run.response,
            "reasoner": reasoner_run.response,
            "critic": critic_run.response,
            "refiner": refiner_run.response,
        },
    )

    try:
        verifier_json = parse_json_response(verifier_run.response)
    except ValueError:
        verifier_json = {
            "correctness": 0.65,
            "relevance": 0.75,
            "completeness": 0.65,
            "consistency": 0.70,
            "clarity": 0.75,
            "confidence": 0.60,
            "issues": ["Verifier returned an unstructured response."],
            "recommendation": "REVIEW",
        }

    try:
        critic_json = parse_json_response(critic_run.response)
    except ValueError:
        critic_json = {
            "summary": critic_run.response,
            "issues": [],
            "recommendation": "REVIEW",
        }

    score = calculate_score(verifier_json)

    consensus = build_consensus(
        verifier=verifier_json,
        planner_response=planner_run.response,
        reasoner_response=reasoner_run.response,
        critic_response=critic_run.response,
        refiner_response=refiner_run.response,
    )

    final_response = await synthesize(
        client=client,
        query=query_text,
        planner=planner_run.response,
        reasoner=reasoner_run.response,
        critic=critic_run.response,
        refiner=refiner_run.response,
        verifier=verifier_run.response,
        consensus=consensus,
    )

    runs = [planner_run, reasoner_run, critic_run, refiner_run, verifier_run]

    # Store agent outputs.
    for run in runs:
        db.add(
            AgentResponse(
                query_id=query.id,
                agent_name=run.name,
                response=run.response,
                response_time=run.response_time,
            )
        )

    # The evaluator/Verifier's score is the principal score for the candidate set.
    for run in [planner_run, reasoner_run, critic_run, refiner_run]:
        adjusted = score.overall
        if run.name == "planner":
            adjusted = max(0.0, score.overall - 0.06)
        elif run.name == "critic":
            adjusted = max(0.0, score.overall - 0.03)

        db.add(
            Evaluation(
                query_id=query.id,
                agent_name=run.name,
                correctness=score.correctness,
                relevance=score.relevance,
                completeness=score.completeness,
                consistency=score.consistency,
                clarity=score.clarity,
                overall_score=round(adjusted, 4),
                issues=json_safe(verifier_json.get("issues", [])),
                recommendation=str(verifier_json.get("recommendation", "REVIEW")),
            )
        )

    # Store the verifier's own evaluation.
    db.add(
        Evaluation(
            query_id=query.id,
            agent_name="verifier",
            correctness=score.correctness,
            relevance=score.relevance,
            completeness=score.completeness,
            consistency=score.consistency,
            clarity=score.clarity,
            overall_score=score.overall,
            issues=json_safe(verifier_json.get("issues", [])),
            recommendation=str(verifier_json.get("recommendation", "REVIEW")),
        )
    )

    total_time = round(time.perf_counter() - overall_start, 4)

    db.add(
        ConsensusResult(
            query_id=query.id,
            consensus_score=consensus["score"],
            verifier_confidence=consensus["verifier_confidence"],
            selected_agent=consensus["selected_agent"],
            final_response=final_response,
            processing_time=total_time,
        )
    )

    db.commit()
    db.refresh(query)

    evaluations = db.query(Evaluation).filter(Evaluation.query_id == query.id).all()

    evaluation_map = {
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

    agent_results = []
    for run in runs:
        agent_results.append(
            {
                "agent_name": run.name,
                "response": run.response,
                "response_time": run.response_time,
                "score": evaluation_map.get(run.name, {}).get("overall_score"),
                "evaluation": evaluation_map.get(run.name),
            }
        )

    return {
        "query_id": query.id,
        "query": query_text,
        "category": category,
        "agents": agent_results,
        "consensus": {
            "score": consensus["score"],
            "verifier_confidence": consensus["verifier_confidence"],
            "selected_agent": consensus["selected_agent"],
            "rankings": consensus["rankings"],
        },
        "final_response": final_response,
        "processing_time": total_time,
        "created_at": query.created_at,
        "critic_analysis": critic_json,
    }


def json_safe(value) -> str:
    if isinstance(value, list):
        return "; ".join(str(item) for item in value)
    return str(value)
