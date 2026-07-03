from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from backend.app.database import get_db
from backend.app.models import User, AgentConfig
from backend.app.schemas import AgentConfigOut, AgentConfigCreate, AgentConfigUpdate
from backend.app.auth import get_current_user

router = APIRouter(prefix="/agents", tags=["agents"])

# Seeding default templates helper
def check_and_seed_agents(db: Session, user_id: int):
    existing = db.query(AgentConfig).filter(AgentConfig.user_id == user_id).first()
    if not existing:
        defaults = [
            {
                "name": "Web Monitor Agent",
                "role": "Web Business Trigger Analyst",
                "goal": "Identify and track key business triggers (funding, hiring) matching target ICP parameters.",
                "backstory": "An expert researcher skilled at identifying trigger events and funding rounds.",
                "llm_model": "Claude 3.5 Sonnet",
                "tools_list": "Brave Search"
            },
            {
                "name": "Company Finder Agent",
                "role": "Target Company Sourcer",
                "goal": "Identify SaaS companies matching size, industry, and trigger parameters.",
                "backstory": "A data engineer specialized in filtering companies from search outputs.",
                "llm_model": "Claude 3.5 Sonnet",
                "tools_list": "Brave Search, Firecrawl Scraper"
            },
            {
                "name": "Company Validator Agent",
                "role": "Company Validation Expert",
                "goal": "Verify company details (website, size, funding) are accurate.",
                "backstory": "A meticulous compliance analyst verifying website data.",
                "llm_model": "Claude 3.5 Sonnet",
                "tools_list": "Firecrawl Scraper"
            },
            {
                "name": "Contact Finder Agent",
                "role": "Decision Maker Finder",
                "goal": "Identify specific contact names matching target personas.",
                "backstory": "A lead generation expert specializing in searching staff pages and roles.",
                "llm_model": "Claude 3.5 Sonnet",
                "tools_list": "Apollo Search"
            },
            {
                "name": "Contact Enricher Agent",
                "role": "Contact Enrichment Analyst",
                "goal": "Find verified emails and phone numbers for contacts.",
                "backstory": "A data enrichment specialist with a knack for validating emails.",
                "llm_model": "Claude 3.5 Sonnet",
                "tools_list": "Apollo Search"
            },
            {
                "name": "Summary Agent",
                "role": "Personalized Outreach Advisor",
                "goal": "Assess ICP match score and construct a personalized sales outreach email copy and recommendation.",
                "backstory": "A professional copywriting coach who drafts high-converting outbound sequences.",
                "llm_model": "Claude 3.5 Sonnet",
                "tools_list": ""
            }
        ]
        
        for item in defaults:
            cfg = AgentConfig(
                user_id=user_id,
                name=item["name"],
                role=item["role"],
                goal=item["goal"],
                backstory=item["backstory"],
                llm_model=item["llm_model"],
                tools_list=item["tools_list"]
            )
            db.add(cfg)
        db.commit()

@router.get("/", response_model=List[AgentConfigOut])
def get_agent_configs(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    check_and_seed_agents(db, current_user.id)
    return db.query(AgentConfig).filter(AgentConfig.user_id == current_user.id).all()

@router.post("/", response_model=AgentConfigOut, status_code=status.HTTP_201_CREATED)
def create_agent_config(
    config_in: AgentConfigCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db_config = AgentConfig(
        user_id=current_user.id,
        name=config_in.name,
        role=config_in.role,
        goal=config_in.goal,
        backstory=config_in.backstory,
        llm_model=config_in.llm_model,
        tools_list=config_in.tools_list
    )
    db.add(db_config)
    db.commit()
    db.refresh(db_config)
    return db_config

@router.put("/{config_id}", response_model=AgentConfigOut)
def update_agent_config(
    config_id: int,
    config_in: AgentConfigUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    config = db.query(AgentConfig).filter(
        AgentConfig.id == config_id,
        AgentConfig.user_id == current_user.id
    ).first()
    
    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent configuration not found"
        )
        
    update_data = config_in.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(config, field, value)
        
    db.commit()
    db.refresh(config)
    return config
