from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from backend.core.database import get_db
from backend.models.user import User
from backend.models.run import Run
from backend.models.eval_result import EvalResult
from backend.api.schemas import EvalResultOut
from backend.core.auth import get_current_user

router = APIRouter(prefix="/evals", tags=["evals"])

@router.get("/runs/{run_id}", response_model=List[EvalResultOut])
def get_run_evaluation_results(
    run_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Verify run belongs to user
    run = db.query(Run).filter(
        Run.id == run_id,
        Run.user_id == current_user.id
    ).first()
    
    if not run:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Discovery run not found."
        )
        
    return db.query(EvalResult).filter(EvalResult.run_id == run_id).all()

@router.get("/agents/{agent_name}", response_model=List[EvalResultOut])
def get_agent_evaluation_history(
    agent_name: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Return evaluations results matching agent name belonging to user's runs
    return db.query(EvalResult).join(Run).filter(
        Run.user_id == current_user.id,
        EvalResult.agent_name == agent_name
    ).order_by(EvalResult.created_at.asc()).all()
