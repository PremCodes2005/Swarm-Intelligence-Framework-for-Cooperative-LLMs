from dataclasses import dataclass


@dataclass
class Score:
    correctness: float
    relevance: float
    completeness: float
    consistency: float
    clarity: float
    overall: float


WEIGHTS = {
    "correctness": 0.30,
    "relevance": 0.20,
    "completeness": 0.20,
    "consistency": 0.15,
    "clarity": 0.15,
}


def clamp(value: float) -> float:
    return max(0.0, min(1.0, float(value)))


def calculate_score(values: dict) -> Score:
    correctness = clamp(values.get("correctness", 0.0))
    relevance = clamp(values.get("relevance", 0.0))
    completeness = clamp(values.get("completeness", 0.0))
    consistency = clamp(values.get("consistency", 0.0))
    clarity = clamp(values.get("clarity", 0.0))

    overall = (
        correctness * WEIGHTS["correctness"]
        + relevance * WEIGHTS["relevance"]
        + completeness * WEIGHTS["completeness"]
        + consistency * WEIGHTS["consistency"]
        + clarity * WEIGHTS["clarity"]
    )

    return Score(
        correctness=correctness,
        relevance=relevance,
        completeness=completeness,
        consistency=consistency,
        clarity=clarity,
        overall=round(overall, 4),
    )
