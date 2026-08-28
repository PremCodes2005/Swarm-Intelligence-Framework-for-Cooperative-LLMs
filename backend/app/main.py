from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import init_db
from app.routes.analytics import router as analytics_router
from app.routes.feedback import router as feedback_router
from app.routes.query import router as query_router

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    description="Cooperative multi-agent LLM framework with consensus and analytics.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup():
    init_db()


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "service": settings.app_name,
        "mock_mode": settings.mock_mode,
        "model": settings.llm_model,
    }


app.include_router(query_router)
app.include_router(feedback_router)
app.include_router(analytics_router)
