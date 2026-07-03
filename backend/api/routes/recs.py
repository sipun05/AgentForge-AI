from fastapi import APIRouter, Depends, status
from pydantic import BaseModel
from typing import List
from backend.models.user import User
from backend.core.auth import get_current_user
from backend.services.recommendation_engine import RecommendationEngine

router = APIRouter(prefix="/recommendations", tags=["recommendations"])

class RecommendationRequest(BaseModel):
    name: str
    min_size: int
    max_size: int
    industries: str
    triggers: str
    personas: str
    geography: str

class RecommendationResponse(BaseModel):
    workflow_suggestion: str
    tools_suggestion: List[str]
    reasoning: str

@router.post("/workflow", response_model=RecommendationResponse)
def get_workflow_recommendations(
    request: RecommendationRequest,
    current_user: User = Depends(get_current_user)
):
    # Parse comma-separated inputs
    industries_list = [i.strip() for i in request.industries.split(",") if i.strip()]
    triggers_list = [t.strip() for t in request.triggers.split(",") if t.strip()]
    personas_list = [p.strip() for p in request.personas.split(",") if p.strip()]
    
    engine = RecommendationEngine()
    recs = engine.recommend_setup(
        name=request.name,
        industries=industries_list,
        triggers=triggers_list,
        personas=personas_list,
        size_min=request.min_size,
        size_max=request.max_size
    )
    
    return recs
