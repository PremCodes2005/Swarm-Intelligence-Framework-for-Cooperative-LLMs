def classify_query(query: str) -> str:
    q = query.lower()

    categories = {
        "data_science": ["data science", "machine learning", "statistics", "pandas", "regression", "classification"],
        "cloud": ["cloud", "aws", "azure", "gcp", "serverless", "virtual machine"],
        "ai": ["artificial intelligence", "llm", "large language", "neural network", "deep learning", "ai"],
        "database": ["sql", "database", "mongodb", "mysql", "postgres", "query"],
        "cybersecurity": ["security", "cyber", "malware", "phishing", "encryption"],
        "software": ["algorithm", "programming", "java", "python", "software", "api"],
    }

    for category, keywords in categories.items():
        if any(keyword in q for keyword in keywords):
            return category

    return "general"
