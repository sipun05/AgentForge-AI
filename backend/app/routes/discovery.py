from typing import List
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, status
from sqlalchemy.orm import Session
from backend.app.database import get_db
from backend.app.models import User, DiscoveryRun, ICPConfig, AgentLog
from backend.app.schemas import DiscoveryRunOut, AgentLogOut
from backend.app.auth import get_current_user

router = APIRouter(prefix="/discovery", tags=["discovery"])

@router.post("/run/{config_id}", response_model=DiscoveryRunOut, status_code=status.HTTP_201_CREATED)
def trigger_discovery_run(
    config_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Verify ICP config belongs to user
    config = db.query(ICPConfig).filter(
        ICPConfig.id == config_id,
        ICPConfig.user_id == current_user.id
    ).first()
    
    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="ICP configuration not found"
        )
        
    # Create a new run record
    db_run = DiscoveryRun(
        user_id=current_user.id,
        icp_config_id=config_id,
        status="RUNNING",
        progress=0,
        companies_found=0,
        contacts_enriched=0
    )
    db.add(db_run)
    db.commit()
    db.refresh(db_run)
    
    # Import here to avoid circular imports
    from backend.app.tasks import start_discovery_task
    
    # Add background task to run the CrewAI agents
    background_tasks.add_task(start_discovery_task, db_run.id)
    
    return db_run

@router.get("/run", response_model=List[DiscoveryRunOut])
def get_discovery_runs(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return db.query(DiscoveryRun).filter(DiscoveryRun.user_id == current_user.id).order_by(DiscoveryRun.created_at.desc()).all()

@router.get("/run/{run_id}", response_model=DiscoveryRunOut)
def get_discovery_run(
    run_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    run = db.query(DiscoveryRun).filter(
        DiscoveryRun.id == run_id,
        DiscoveryRun.user_id == current_user.id
    ).first()
    
    if not run:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Discovery run not found"
        )
    return run

@router.get("/run/{run_id}/logs", response_model=List[AgentLogOut])
def get_discovery_run_logs(
    run_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Verify run belongs to user
    run = db.query(DiscoveryRun).filter(
        DiscoveryRun.id == run_id,
        DiscoveryRun.user_id == current_user.id
    ).first()
    
    if not run:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Discovery run not found"
        )
        
    return db.query(AgentLog).filter(AgentLog.run_id == run_id).order_by(AgentLog.created_at.asc()).all()
