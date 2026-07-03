from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from backend.app.database import get_db
from backend.app.models import User, Prospect, DiscoveryRun
from backend.app.schemas import ProspectOut, ProspectUpdate
from backend.app.auth import get_current_user

router = APIRouter(prefix="/prospects", tags=["prospects"])

@router.get("/run/{run_id}", response_model=List[ProspectOut])
def get_run_prospects(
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
        
    return db.query(Prospect).filter(Prospect.run_id == run_id).all()

@router.get("/approved", response_model=List[ProspectOut])
def get_approved_prospects(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Retrieve all approved prospects belonging to this user
    return db.query(Prospect).join(DiscoveryRun).filter(
        DiscoveryRun.user_id == current_user.id,
        Prospect.status == "APPROVED"
    ).all()

@router.put("/{prospect_id}", response_model=ProspectOut)
def update_prospect(
    prospect_id: int,
    prospect_in: ProspectUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Verify prospect belongs to current user
    prospect = db.query(Prospect).join(DiscoveryRun).filter(
        Prospect.id == prospect_id,
        DiscoveryRun.user_id == current_user.id
    ).first()
    
    if not prospect:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Prospect not found"
        )
        
    # Update fields
    update_data = prospect_in.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(prospect, field, value)
        
    db.commit()
    db.refresh(prospect)
    
    # If run has no more pending prospects and status is still RUNNING/AWAITING_REVIEW,
    # we can see if it should mark the run status to COMPLETED once all reviewed.
    # However, keeping it simple: run status AWAITING_REVIEW stays so they can see past runs.
    
    return prospect

@router.post("/run/{run_id}/approve-all", response_model=List[ProspectOut])
def approve_all_prospects(
    run_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Verify run
    run = db.query(DiscoveryRun).filter(
        DiscoveryRun.id == run_id,
        DiscoveryRun.user_id == current_user.id
    ).first()
    
    if not run:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Discovery run not found"
        )
        
    prospects = db.query(Prospect).filter(Prospect.run_id == run_id).all()
    for p in prospects:
        p.status = "APPROVED"
        
    # Set run status to COMPLETED
    run.status = "COMPLETED"
    
    db.commit()
    return prospects
