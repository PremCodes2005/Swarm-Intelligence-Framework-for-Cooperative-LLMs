from app.services.category import classify_query


def test_cloud_category():
    assert classify_query("What is cloud computing?") == "cloud"


def test_general_category():
    assert classify_query("Tell me a short story about a tree.") == "general"
