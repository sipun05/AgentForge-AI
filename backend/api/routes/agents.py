from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from backend.core.database import get_db
from backend.models.user import User
from backend.models.agent_config import AgentConfig, AgentToolSettings
from backend.models.tool_registry import ToolRegistry
from backend.api.schemas import AgentConfigOut, AgentConfigCreate, AgentConfigUpdate
from backend.core.auth import get_current_user

router = APIRouter(prefix="/agents", tags=["agents"])

# Seeder helper for default agents configurations templates (SaaS default crew)
def seed_default_user_agents(db: Session, user_id: str):
    existing = db.query(AgentConfig).filter(AgentConfig.user_id == user_id).first()
    if not existing:
        defaults = [
            {"name": "Planner Agent", "role": "Strategic Prospect Discovery Planner", "goal": "Understand target ICP config, determine active agents sequence and orchestrate discovery.", "backstory": "Expert B2B sales strategist with 20 years experience.", "tools": []},
            {"name": "Web Monitor Agent", "role": "Business Signal Intelligence Analyst", "goal": "Monitor Brave search results for funding and hiring triggers.", "backstory": "Expert researcher skilled at identifying trigger events and funding rounds.", "tools": ["Brave Search"]},
            {"name": "Company Finder Agent", "role": "ICP Matching Specialist", "goal": "Find companies matching ICP parameters and score them.", "backstory": "A data engineer specialized in filtering companies from search outputs.", "tools": ["Brave Search", "Firecrawl Scraper"]},
            {"name": "Company Validator Agent", "role": "Company Intelligence Verifier", "goal": "Scrape homepage data via Firecrawl and audit funding/headcount details.", "backstory": "A detail-oriented compliance analyst verifying website data.", "tools": ["Firecrawl Scraper"]},
            {"name": "Contact Finder Agent", "role": "Decision Maker Identification Expert", "goal": "Identify contact names matching personas at validated target companies.", "backstory": "A lead generation expert specializing in searching staff pages and roles.", "tools": ["Apollo Search"]},
            {"name": "Contact Enricher Agent", "role": "Contact Intelligence Specialist", "goal": "Find emails and LinkedIn details for target contacts.", "backstory": "A data enrichment specialist with a knack for validating emails.", "tools": ["Apollo Search"]},
            {"name": "Summary Agent", "role": "Prospect Intelligence Summarizer", "goal": "Draft executive summaries, matches reasons, and Next Best Actions Outreach angles.", "backstory": "A professional copywriting coach who drafts high-converting outbound sequences.", "tools": []},
            {"name": "Excel Reporter Agent", "role": "Data Export Specialist", "goal": "Write prospects lists to multi-sheet Excel files with formatting.", "backstory": "Excel spreadsheet automation expert.", "tools": ["Excel Exporter"]},
            {"name": "Eval Agent", "role": "AI Quality Assurance Analyst", "goal": "Verify and score agent outputs for faithfulness and hallucination.", "backstory": "QA verification checker.", "tools": ["DeepEval Checker"]}
        ]
        for item in defaults:
            cfg = AgentConfig(
                user_id=user_id,
                name=item["name"],
                role=item["role"],
                goal=item["goal"],
                backstory=item["backstory"],
                llm_provider="claude",
                is_active=True
            )
            db.add(cfg)
            db.commit()
            db.refresh(cfg)
            # Add tool settings
            for tool_name in item["tools"]:
                # Ensure tool exists in registry
                t_reg = db.query(ToolRegistry).filter(ToolRegistry.name == tool_name).first()
                if not t_reg:
                    t_reg = ToolRegistry(name=tool_name, description=f"{tool_name} registry entry", is_globally_enabled=True)
                    db.add(t_reg)
                    db.commit()
                    db.refresh(t_reg)
                t_set = AgentToolSettings(
                    agent_config_id=cfg.id,
                    tool_name=tool_name,
                    is_enabled=True
                )
                db.add(t_set)
            db.commit()

@router.get("/", response_model=List[AgentConfigOut])
def get_agent_configs(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    seed_default_user_agents(db, current_user.id)
    return db.query(AgentConfig).filter(AgentConfig.user_id == current_user.id).all()

@router.post("/", response_model=AgentConfigOut, status_code=status.HTTP_201_CREATED)
def create_agent_config(
    config_in: AgentConfigCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db_cfg = AgentConfig(
        user_id=current_user.id,
        name=config_in.name,
        role=config_in.role,
        goal=config_in.goal,
        backstory=config_in.backstory,
        llm_provider=config_in.llm_provider,
        is_active=config_in.is_active
    )
    db.add(db_cfg)
    db.commit()
    db.refresh(db_cfg)
    return db_cfg

@router.put("/{id}", response_model=AgentConfigOut)
def update_agent_config(
    id: str,
    config_in: AgentConfigUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    cfg = db.query(AgentConfig).filter(
        AgentConfig.id == id,
        AgentConfig.user_id == current_user.id
    ).first()
    
    if not cfg:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent config not found."
        )
        
    update_data = config_in.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(cfg, field, value)
        
    db.commit()
    db.refresh(cfg)
    return cfg

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_agent_config(
    id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    cfg = db.query(AgentConfig).filter(
        AgentConfig.id == id,
        AgentConfig.user_id == current_user.id
    ).first()
    
    if not cfg:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent config not found."
        )
        
    # Cascade deletes settings automatically
    db.delete(cfg)
    db.commit()
    return None

@router.patch("/{id}/tools/{name}")
def toggle_agent_tool(
    id: str,
    name: str,
    is_enabled: bool,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Verify agent belongs to user
    cfg = db.query(AgentConfig).filter(
        AgentConfig.id == id,
        AgentConfig.user_id == current_user.id
    ).first()
    
    if not cfg:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent configuration profile not found."
        )
        
    # Check if settings exists
    setting = db.query(AgentToolSettings).filter(
        AgentToolSettings.agent_config_id == id,
        AgentToolSettings.tool_name == name
    ).first()
    
    if setting:
        setting.is_enabled = is_enabled
    else:
        # Create setting
        setting = AgentToolSettings(
            agent_config_id=id,
            tool_name=name,
            is_enabled=is_enabled
        )
        db.add(setting)
        
    db.commit()
    return {"agent_config_id": id, "tool_name": name, "is_enabled": is_enabled}

@router.get("/{id}/tools")
def get_agent_tools_settings(
    id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    cfg = db.query(AgentConfig).filter(
        AgentConfig.id == id,
        AgentConfig.user_id == current_user.id
    ).first()
    
    if not cfg:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent configuration profile not found."
        )
        
    settings_list = db.query(AgentToolSettings).filter(AgentToolSettings.agent_config_id == id).all()
    return {s.tool_name: s.is_enabled for s in settings_list}
