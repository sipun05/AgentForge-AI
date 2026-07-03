from fastapi import APIRouter, Depends, status
from pydantic import BaseModel
from typing import List
from backend.app.models import User
from backend.app.auth import get_current_user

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
    industries_list = [i.strip() for i in request.industries.split(",") if i.strip()]
    triggers_list = [t.strip() for t in request.triggers.split(",") if t.strip()]
    
    # Recommendation logic based on inputs
    suggested_tools = ["Brave Search"]
    
    if "SaaS" in industries_list or "Fintech" in industries_list:
        suggested_tools.append("Firecrawl Scraper")
        
    suggested_tools.append("Apollo Search")
    
    # If notifications plugin might be helpful
    if "Hiring" in request.triggers or "Series A" in request.triggers:
        suggested_tools.append("Slack Notifications")
        
    reasoning = (
        f"For targeting '{request.name}' with headcount {request.min_size}-{request.max_size} in {request.geography}, "
        f"we suggest using a sequential discovery pipeline. Since the target industries contain {', '.join(industries_list)}, "
        f"it is critical to scrape company homepages via Firecrawl to validate their actual B2B business model before enriched lookup."
    )
    
    workflow = "Web Monitor ➡️ Company Finder ➡️ Company Validator ➡️ Contact Finder ➡️ Contact Enricher ➡️ Summary Coach"
    
    return {
        "workflow_suggestion": workflow,
        "tools_suggestion": suggested_tools,
        "reasoning": reasoning
    }
