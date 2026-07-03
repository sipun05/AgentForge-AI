from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from backend.app.database import get_db
from backend.app.models import User, ICPConfig
from backend.app.schemas import ICPConfigCreate, ICPConfigOut
from backend.app.auth import get_current_user

router = APIRouter(prefix="/icp", tags=["icp"])

@router.post("/parse")
def parse_icp_description(payload: dict):
    description = payload.get("description", "")
    from backend.app.utils.icp_parser import parse_icp_text
    return parse_icp_text(description)

@router.post("/", response_model=ICPConfigOut, status_code=status.HTTP_201_CREATED)
def create_icp_config(
    config_in: ICPConfigCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db_config = ICPConfig(
        user_id=current_user.id,
        name=config_in.name,
        min_size=config_in.min_size,
        max_size=config_in.max_size,
        industries=config_in.industries,
        triggers=config_in.triggers,
        personas=config_in.personas,
        geography=config_in.geography
    )
    db.add(db_config)
    db.commit()
    db.refresh(db_config)
    return db_config

@router.get("/", response_model=List[ICPConfigOut])
def get_icp_configs(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return db.query(ICPConfig).filter(ICPConfig.user_id == current_user.id).all()

@router.get("/{config_id}", response_model=ICPConfigOut)
def get_icp_config(
    config_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    config = db.query(ICPConfig).filter(
        ICPConfig.id == config_id,
        ICPConfig.user_id == current_user.id
    ).first()
    
    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="ICP configuration not found"
        )
    return config

@router.delete("/{config_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_icp_config(
    config_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    config = db.query(ICPConfig).filter(
        ICPConfig.id == config_id,
        ICPConfig.user_id == current_user.id
    ).first()
    
    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="ICP configuration not found"
        )
        
    db.delete(config)
    db.commit()
    return None
