from app.services.evaluator import calculate_score


def test_score_is_weighted():
    result = calculate_score(
        {
            "correctness": 1,
            "relevance": 1,
            "completeness": 1,
            "consistency": 1,
            "clarity": 1,
        }
    )

    assert result.overall == 1.0


def test_score_is_clamped():
    result = calculate_score(
        {
            "correctness": 2,
            "relevance": -1,
            "completeness": 0.5,
            "consistency": 0.5,
            "clarity": 0.5,
        }
    )

    assert 0 <= result.overall <= 1
