from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.feedback import Feedback
from app.models.query import Query
from app.schemas.query import FeedbackRequest

router = APIRouter(prefix="/api", tags=["feedback"])


@router.post("/feedback")
def create_feedback(payload: FeedbackRequest, db: Session = Depends(get_db)):
    query = db.get(Query, payload.query_id)

    if not query:
        raise HTTPException(status_code=404, detail="Query not found.")

    feedback = Feedback(
        query_id=payload.query_id,
        rating=payload.rating,
        feedback_text=payload.feedback_text.strip(),
    )

    db.add(feedback)
    db.commit()

    return {
        "success": True,
        "message": "Feedback stored successfully.",
        "feedback_id": feedback.id,
    }
