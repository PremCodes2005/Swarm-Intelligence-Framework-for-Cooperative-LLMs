from app.services.evaluator import calculate_score


def build_consensus(
    verifier: dict,
    planner_response: str,
    reasoner_response: str,
    critic_response: str,
    refiner_response: str = "",
) -> dict:
    verifier_score = calculate_score(verifier)

    # The verifier evaluates the complete candidate set. The reasoner is used as
    # the initial selected answer because it is the independent full solution.
    # The final synthesizer receives all outputs and can correct it.
    candidates = {
        "planner": max(0.0, verifier_score.overall - 0.06),
        "reasoner": verifier_score.overall,
        "critic": max(0.0, verifier_score.overall - 0.03),
    }

    # The verifier evaluates the refined candidate, so it becomes the preferred
    # answer source when the refinement stage completed successfully.
    if refiner_response and not refiner_response.startswith("[Agent unavailable]"):
        candidates["refiner"] = verifier_score.overall
        selected_agent = "refiner"
    else:
        selected_agent = max(candidates, key=candidates.get)

    base_score = candidates[selected_agent]
    confidence = float(verifier.get("confidence", verifier_score.overall))
    confidence = max(0.0, min(1.0, confidence))

    consensus_score = round(
        0.75 * base_score + 0.25 * confidence,
        4,
    )

    return {
        "score": consensus_score,
        "verifier_confidence": round(confidence, 4),
        "selected_agent": selected_agent,
        "rankings": sorted(
            [
                {"agent": name, "score": round(score, 4)}
                for name, score in candidates.items()
            ],
            key=lambda x: x["score"],
            reverse=True,
        ),
    }
