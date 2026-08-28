from app.services.consensus import build_consensus


def test_consensus_returns_expected_fields():
    result = build_consensus(
        {
            "correctness": 0.9,
            "relevance": 0.9,
            "completeness": 0.8,
            "consistency": 0.9,
            "clarity": 0.8,
            "confidence": 0.9,
        },
        "plan",
        "reason",
        "critic",
    )

    assert "score" in result
    assert "selected_agent" in result
    assert 0 <= result["score"] <= 1
