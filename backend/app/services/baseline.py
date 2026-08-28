import time

from app.services.llm_client import LLMClient


async def run_single_llm(query: str) -> dict:
    client = LLMClient()
    started = time.perf_counter()

    response = await client.chat(
        system_prompt=(
            "You are a general-purpose single LLM answering a user directly. "
            "Answer the query clearly and accurately. Do not discuss internal "
            "reasoning or hidden chain-of-thought."
        ),
        user_prompt=f"Query: {query}",
        temperature=0.2,
    )

    return {
        "method": "single_llm_baseline",
        "response": response,
        "processing_time": round(time.perf_counter() - started, 4),
    }
