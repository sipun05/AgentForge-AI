from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from backend.core.database import get_db
from backend.models.user import User, ICPConfig
from backend.api.schemas import ICPConfigOut, ICPConfigCreate
from backend.core.auth import get_current_user

router = APIRouter(prefix="/icp-configs", tags=["icp-configs"])

@router.post("/", response_model=ICPConfigOut, status_code=status.HTTP_201_CREATED)
def create_icp_config(
    icp_in: ICPConfigCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db_icp = ICPConfig(
        user_id=current_user.id,
        name=icp_in.name,
        industries=", ".join(icp_in.industries),
        company_size_min=icp_in.company_size_min,
        company_size_max=icp_in.company_size_max,
        funding_stages=", ".join(icp_in.funding_stages),
        geographies=", ".join(icp_in.geographies),
        trigger_types=", ".join(icp_in.trigger_types),
        target_personas=", ".join(icp_in.target_personas),
        tech_stack=", ".join(icp_in.tech_stack),
        icp_score_threshold=icp_in.icp_score_threshold
    )
    db.add(db_icp)
    db.commit()
    db.refresh(db_icp)
    
    # Return formatted schema
    return parse_icp_config_out(db_icp)

@router.get("/", response_model=List[ICPConfigOut])
def list_icp_configs(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    configs = db.query(ICPConfig).filter(ICPConfig.user_id == current_user.id).all()
    return [parse_icp_config_out(c) for c in configs]

@router.put("/{id}", response_model=ICPConfigOut)
def update_icp_config(
    id: str,
    icp_in: ICPConfigCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    icp = db.query(ICPConfig).filter(
        ICPConfig.id == id,
        ICPConfig.user_id == current_user.id
    ).first()
    
    if not icp:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="ICP configuration not found."
        )
        
    icp.name = icp_in.name
    icp.industries = ", ".join(icp_in.industries)
    icp.company_size_min = icp_in.company_size_min
    icp.company_size_max = icp_in.company_size_max
    icp.funding_stages = ", ".join(icp_in.funding_stages)
    icp.geographies = ", ".join(icp_in.geographies)
    icp.trigger_types = ", ".join(icp_in.trigger_types)
    icp.target_personas = ", ".join(icp_in.target_personas)
    icp.tech_stack = ", ".join(icp_in.tech_stack)
    icp.icp_score_threshold = icp_in.icp_score_threshold
    
    db.commit()
    db.refresh(icp)
    return parse_icp_config_out(icp)

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_icp_config(
    id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    icp = db.query(ICPConfig).filter(
        ICPConfig.id == id,
        ICPConfig.user_id == current_user.id
    ).first()
    
    if not icp:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="ICP configuration not found."
        )
        
    db.delete(icp)
    db.commit()
    return None

# Helper to deserialize list strings back to schemas array
def parse_icp_config_out(cfg: ICPConfig) -> ICPConfigOut:
    return ICPConfigOut(
        id=cfg.id,
        user_id=cfg.user_id,
        name=cfg.name,
        industries=[i.strip() for i in cfg.industries.split(",") if i.strip()] if cfg.industries else [],
        company_size_min=cfg.company_size_min,
        company_size_max=cfg.company_size_max,
        funding_stages=[f.strip() for f in cfg.funding_stages.split(",") if f.strip()] if cfg.funding_stages else [],
        geographies=[g.strip() for g in cfg.geographies.split(",") if g.strip()] if cfg.geographies else [],
        trigger_types=[t.strip() for t in cfg.trigger_types.split(",") if t.strip()] if cfg.trigger_types else [],
        target_personas=[p.strip() for p in cfg.target_personas.split(",") if p.strip()] if cfg.target_personas else [],
        tech_stack=[s.strip() for s in cfg.tech_stack.split(",") if s.strip()] if cfg.tech_stack else [],
        icp_score_threshold=cfg.icp_score_threshold,
        created_at=cfg.created_at
    )
