from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.database.connection import get_db
from backend.app.schemas.recommendation import RecommendationRequest, RecommendationResponse
from backend.app.services import recommendation_service

router = APIRouter()


@router.get("", response_model=RecommendationResponse, summary="Pit stop and tire recommendations")
def get_recommendations(
    req: RecommendationRequest = Depends(),
    db: Session = Depends(get_db),
):
    """
    Return AI-powered pit window and tire compound recommendations based on
    current race state: tire age, degradation, gap to cars ahead/behind.

    Flags undercut threats and overcut opportunities.
    """
    return recommendation_service.recommend(db, req)
