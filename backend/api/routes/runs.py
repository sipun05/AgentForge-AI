from typing import List
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from backend.core.database import get_db
from backend.models.user import User, ICPConfig
from backend.models.run import Run, AgentLog
from backend.models.prospect import Prospect
from backend.api.schemas import RunOut, ProspectOut
from backend.core.auth import get_current_user
from backend.core.job_queue import queue

router = APIRouter(prefix="/runs", tags=["runs"])

@router.post("/", response_model=RunOut, status_code=status.HTTP_201_CREATED)
def start_discovery_run(
    icp_config_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Verify target ICP config exists and belongs to user
    icp = db.query(ICPConfig).filter(
        ICPConfig.id == icp_config_id,
        ICPConfig.user_id == current_user.id
    ).first()
    
    if not icp:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="ICP configuration profile not found."
        )
        
    # Create the run record
    db_run = Run(
        user_id=current_user.id,
        icp_config_id=icp_config_id,
        status="running",
        current_agent="Planner Agent",
        companies_found=0,
        contacts_found=0,
        prospects_approved=0,
        started_at=datetime.utcnow()
    )
    db.add(db_run)
    db.commit()
    db.refresh(db_run)
    
    # Import tasks dynamically to prevent circular dependencies
    from backend.workers.run_worker import start_agent_discovery_pipeline
    
    # Enqueue pipeline in background
    queue.enqueue(start_agent_discovery_pipeline, db_run.id)
    
    return db_run

@router.get("/", response_model=List[RunOut])
def get_runs(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return db.query(Run).filter(Run.user_id == current_user.id).order_by(Run.created_at.desc()).all()

@router.get("/{run_id}", response_model=RunOut)
def get_run_details(
    run_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    run = db.query(Run).filter(
        Run.id == run_id,
        Run.user_id == current_user.id
    ).first()
    
    if not run:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Discovery run not found."
        )
    return run

@router.get("/{run_id}/status")
def get_run_live_status(
    run_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    run = db.query(Run).filter(
        Run.id == run_id,
        Run.user_id == current_user.id
    ).first()
    
    if not run:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Discovery run not found."
        )
        
    # Calculate progress % manually based on current agent status
    progress = 0
    if run.status == "complete":
        progress = 100
    elif run.status == "awaiting_review":
        progress = 90
    elif run.status == "failed":
        progress = 100
    else:
        agent_weights = {
            "Planner Agent": 10,
            "Web Monitor Agent": 25,
            "Company Finder Agent": 40,
            "Company Validator Agent": 55,
            "Contact Finder Agent": 70,
            "Contact Enricher Agent": 80,
            "Summary Agent": 85,
            "Excel Reporter Agent": 90,
            "Eval Agent": 95
        }
        progress = agent_weights.get(run.current_agent, 10)
        
    return {
        "run_id": run.id,
        "status": run.status,
        "current_agent": run.current_agent,
        "progress": progress,
        "companies_found": run.companies_found,
        "contacts_found": run.contacts_found,
        "prospects_approved": run.prospects_approved
    }

@router.get("/{run_id}/prospects", response_model=List[ProspectOut])
def get_run_prospects(
    run_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    run = db.query(Run).filter(
        Run.id == run_id,
        Run.user_id == current_user.id
    ).first()
    
    if not run:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Discovery run not found."
        )
        
    return db.query(Prospect).filter(Prospect.run_id == run_id).all()

@router.get("/{run_id}/logs")
def get_run_agent_logs(
    run_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    run = db.query(Run).filter(
        Run.id == run_id,
        Run.user_id == current_user.id
    ).first()
    
    if not run:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Discovery run not found."
        )
        
    logs = db.query(AgentLog).filter(AgentLog.run_id == run_id).order_by(AgentLog.created_at.asc()).all()
    return [{"agent_name": l.agent_name, "log_message": l.log_message, "created_at": l.created_at} for l in logs]
