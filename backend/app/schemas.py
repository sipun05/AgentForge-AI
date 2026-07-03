from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import List, Optional

# --- Auth Schemas ---
class UserCreate(BaseModel):
    email: EmailStr
    password: str

class UserOut(BaseModel):
    id: int
    email: EmailStr
    is_active: bool

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None


# --- ICP Configuration Schemas ---
class ICPConfigBase(BaseModel):
    name: str
    min_size: int = Field(50, ge=1)
    max_size: int = Field(500, ge=1)
    industries: str  # Comma-separated
    triggers: str    # Comma-separated
    personas: str    # Comma-separated
    geography: str = "United States"

class ICPConfigCreate(ICPConfigBase):
    pass

class ICPConfigOut(ICPConfigBase):
    id: int
    user_id: int
    created_at: datetime

    class Config:
        from_attributes = True


# --- Prospect Schemas ---
class ProspectBase(BaseModel):
    status: str = "PENDING"
    company_name: str
    company_website: Optional[str] = None
    company_size: Optional[int] = None
    company_industry: Optional[str] = None
    company_funding: Optional[str] = None
    company_trigger_event: Optional[str] = None
    
    contact_name: Optional[str] = None
    contact_title: Optional[str] = None
    contact_email: Optional[str] = None
    contact_phone: Optional[str] = None
    contact_linkedin: Optional[str] = None
    
    icp_match_score: int = 0
    notes: Optional[str] = None
    recommended_next_action: Optional[str] = None
    
    # DeepEval Quality Scores
    faithfulness_score: float = 0.0
    relevancy_score: float = 0.0

class ProspectUpdate(BaseModel):
    status: Optional[str] = None
    notes: Optional[str] = None
    company_name: Optional[str] = None
    company_website: Optional[str] = None
    company_size: Optional[int] = None
    company_industry: Optional[str] = None
    company_funding: Optional[str] = None
    company_trigger_event: Optional[str] = None
    contact_name: Optional[str] = None
    contact_title: Optional[str] = None
    contact_email: Optional[str] = None
    contact_phone: Optional[str] = None
    contact_linkedin: Optional[str] = None
    icp_match_score: Optional[int] = None
    recommended_next_action: Optional[str] = None
    faithfulness_score: Optional[float] = None
    relevancy_score: Optional[float] = None

class ProspectOut(ProspectBase):
    id: int
    run_id: int
    created_at: datetime

    class Config:
        from_attributes = True


# --- Discovery Run Schemas ---
class DiscoveryRunOut(BaseModel):
    id: int
    user_id: int
    icp_config_id: int
    status: str
    progress: int
    companies_found: int
    contacts_enriched: int
    faithfulness_score: float = 0.0
    relevancy_score: float = 0.0
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# --- Agent Log Schemas ---
class AgentLogOut(BaseModel):
    id: int
    run_id: int
    agent_name: str
    log_message: str
    created_at: datetime

    class Config:
        from_attributes = True


# --- Tool Registry Schemas ---
class ToolOut(BaseModel):
    id: int
    name: str
    description: str
    category: str
    is_enabled: bool
    health_status: str
    updated_at: datetime

    class Config:
        from_attributes = True

class ToolUpdate(BaseModel):
    is_enabled: Optional[bool] = None
    health_status: Optional[str] = None


# --- Agent Config Schemas ---
class AgentConfigBase(BaseModel):
    name: str
    role: str
    goal: str
    backstory: str
    llm_model: str = "Claude 3.5 Sonnet"
    tools_list: str = ""

class AgentConfigCreate(AgentConfigBase):
    pass

class AgentConfigUpdate(BaseModel):
    name: Optional[str] = None
    role: Optional[str] = None
    goal: Optional[str] = None
    backstory: Optional[str] = None
    llm_model: Optional[str] = None
    tools_list: Optional[str] = None

class AgentConfigOut(AgentConfigBase):
    id: int
    user_id: int

    class Config:
        from_attributes = True


# --- Plugin Schemas ---
class PluginOut(BaseModel):
    id: int
    name: str
    description: str
    icon: str
    is_installed: bool
    author: str
    updated_at: datetime

    class Config:
        from_attributes = True
