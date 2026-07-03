from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.core.database import get_db
from backend.models.user import User
from backend.models.run import Run
from backend.models.prospect import Prospect
from backend.models.company import Company
from backend.core.auth import get_current_user

router = APIRouter(prefix="/analytics", tags=["analytics"])

@router.get("/dashboard")
def get_kpi_dashboard_analytics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Fetch runs belonging to user
    runs = db.query(Run).filter(Run.user_id == current_user.id).all()
    run_ids = [r.id for r in runs]
    
    total_runs = len(runs)
    
    total_sourced_companies = sum([r.companies_found for r in runs])
    total_sourced_contacts = sum([r.contacts_found for r in runs])
    
    # Approved count
    approved_leads = db.query(Prospect).filter(
        Prospect.run_id.in_(run_ids) if run_ids else False,
        Prospect.status == "approved"
    ).all()
    total_approved = len(approved_leads)
    
    # Calculate approval rate
    approval_rate = 0.0
    if total_sourced_companies > 0:
        approval_rate = round((total_approved / total_sourced_companies) * 100, 1)
        
    # Calculate average ICP Match Score
    avg_icp_score = 0.0
    if approved_leads:
        # Resolve company score
        company_ids = [p.company_id for p in approved_leads]
        companies = db.query(Company).filter(Company.id.in_(company_ids)).all()
        if companies:
            avg_icp_score = round(sum([c.icp_score for c in companies]) / len(companies), 1)
            
    # Recommendations trigger checks
    recs = "Everything looks optimal. Start another Discovery run."
    if total_runs > 0:
        # Check tool status degradations
        from backend.models.tool_registry import ToolRegistry
        degraded = db.query(ToolRegistry).filter(ToolRegistry.health_status == "degraded").all()
        if degraded:
            recs = f"AI Advice: Re-enable/fix keys for degraded tools: {', '.join([d.name for d in degraded])} for improved lead precision."
        else:
            recs = "AI Advice: Based on your last runs, we recommend installing HubSpot or Slack plugins to automate workflows."

    return {
        "total_runs": total_runs,
        "companies_sourced": total_sourced_companies,
        "contacts_enriched": total_sourced_contacts,
        "approved_leads": total_approved,
        "approval_rate": approval_rate,
        "avg_icp_score": avg_icp_score,
        "recommendation": recs
    }

@router.get("/runs")
def get_run_history_trends(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    runs = db.query(Run).filter(Run.user_id == current_user.id).order_by(Run.created_at.asc()).all()
    results = []
    
    for r in runs:
        results.append({
            "run_id": r.id,
            "date": r.created_at.strftime("%Y-%m-%d %H:%M"),
            "companies_found": r.companies_found,
            "contacts_found": r.contacts_found,
            "approved": r.prospects_approved,
            "status": r.status
        })
        
    return results
