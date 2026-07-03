from typing import List
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from backend.core.database import get_db
from backend.models.user import User
from backend.models.run import Run
from backend.models.prospect import Prospect
from backend.api.schemas import ProspectOut, ProspectUpdate
from backend.core.auth import get_current_user

router = APIRouter(prefix="/prospects", tags=["prospects"])

@router.get("/approved", response_model=List[ProspectOut])
def get_approved_prospects(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Fetch all approved prospects where the parent run belongs to the logged-in user
    return db.query(Prospect).join(Run).filter(
        Run.user_id == current_user.id,
        Prospect.status == "approved"
    ).all()

@router.get("/{id}", response_model=ProspectOut)
def get_prospect_detail(
    id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    prospect = db.query(Prospect).join(Run).filter(
        Prospect.id == id,
        Run.user_id == current_user.id
    ).first()
    
    if not prospect:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Prospect lead not found."
        )
    return prospect

@router.patch("/{id}", response_model=ProspectOut)
def update_prospect_fields(
    id: str,
    prospect_in: ProspectUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    prospect = db.query(Prospect).join(Run).filter(
        Prospect.id == id,
        Run.user_id == current_user.id
    ).first()
    
    if not prospect:
        raise HTTPException(
            status_code=status.HTTP_440_NOT_FOUND,
            detail="Prospect lead not found."
        )
        
    update_data = prospect_in.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(prospect, field, value)
        
    db.commit()
    db.refresh(prospect)
    return prospect

@router.patch("/{id}/approve", response_model=ProspectOut)
def approve_prospect(
    id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    prospect = db.query(Prospect).join(Run).filter(
        Prospect.id == id,
        Run.user_id == current_user.id
    ).first()
    
    if not prospect:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Prospect lead not found."
        )
        
    # Toggle status if not approved yet
    if prospect.status != "approved":
        prospect.status = "approved"
        prospect.reviewed_by = current_user.id
        prospect.reviewed_at = datetime.utcnow()
        
        # Increment approved counter in run metadata
        run = db.query(Run).filter(Run.id == prospect.run_id).first()
        if run:
            run.prospects_approved += 1
            
            # If all prospects reviewed, we can optionally set the run as complete
            pending_count = db.query(Prospect).filter(
                Prospect.run_id == run.id,
                Prospect.status == "pending"
            ).count()
            if pending_count == 0:
                run.status = "complete"
                run.completed_at = datetime.utcnow()
                
        db.commit()
        db.refresh(prospect)
        
    return prospect

@router.patch("/{id}/reject", response_model=ProspectOut)
def reject_prospect(
    id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    prospect = db.query(Prospect).join(Run).filter(
        Prospect.id == id,
        Run.user_id == current_user.id
    ).first()
    
    if not prospect:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Prospect lead not found."
        )
        
    if prospect.status != "rejected":
        # Decrement approved counter if it was previously approved
        if prospect.status == "approved":
            run = db.query(Run).filter(Run.id == prospect.run_id).first()
            if run and run.prospects_approved > 0:
                run.prospects_approved -= 1
                
        prospect.status = "rejected"
        prospect.reviewed_by = current_user.id
        prospect.reviewed_at = datetime.utcnow()
        
        # Complete run check
        run = db.query(Run).filter(Run.id == prospect.run_id).first()
        if run:
            pending_count = db.query(Prospect).filter(
                Prospect.run_id == run.id,
                Prospect.status == "pending"
            ).count()
            if pending_count == 0:
                run.status = "complete"
                run.completed_at = datetime.utcnow()
                
        db.commit()
        db.refresh(prospect)
        
    return prospect

@router.post("/run/{run_id}/approve-all", response_model=List[ProspectOut])
def approve_all_prospects(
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
        
    prospects = db.query(Prospect).filter(
        Prospect.run_id == run_id,
        Prospect.status == "pending"
    ).all()
    
    for p in prospects:
        p.status = "approved"
        p.reviewed_by = current_user.id
        p.reviewed_at = datetime.utcnow()
        run.prospects_approved += 1
        
    run.status = "complete"
    run.completed_at = datetime.utcnow()
    db.commit()
    
    return db.query(Prospect).filter(Prospect.run_id == run_id).all()
