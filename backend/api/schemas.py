from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import List, Optional, Dict, Any

# --- Auth Schemas ---
class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: Optional[str] = None

class UserOut(BaseModel):
    id: str
    email: EmailStr
    full_name: Optional[str] = None
    role: str

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None


# --- ICP Configuration Schemas ---
class ICPConfigCreate(BaseModel):
    name: str
    industries: List[str]
    company_size_min: int = Field(50, ge=1)
    company_size_max: int = Field(500, ge=1)
    funding_stages: List[str]
    geographies: List[str]
    trigger_types: List[str]
    target_personas: List[str]
    tech_stack: List[str]
    icp_score_threshold: int = Field(60, ge=0, le=100)

class ICPConfigOut(BaseModel):
    id: str
    user_id: str
    name: str
    industries: List[str]
    company_size_min: int
    company_size_max: int
    funding_stages: List[str]
    geographies: List[str]
    trigger_types: List[str]
    target_personas: List[str]
    tech_stack: List[str]
    icp_score_threshold: int
    created_at: datetime

    class Config:
        from_attributes = True


# --- Agent Builder Config Schemas ---
class AgentConfigCreate(BaseModel):
    name: str
    role: str
    goal: str
    backstory: str
    llm_provider: str = "claude"
    is_active: bool = True

class AgentConfigUpdate(BaseModel):
    name: Optional[str] = None
    role: Optional[str] = None
    goal: Optional[str] = None
    backstory: Optional[str] = None
    llm_provider: Optional[str] = None
    is_active: Optional[bool] = None

class AgentConfigOut(BaseModel):
    id: str
    user_id: str
    name: str
    role: str
    goal: str
    backstory: str
    llm_provider: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# --- Tool Registry Schemas ---
class ToolOut(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    mcp_server_url: Optional[str] = None
    required_api_key: Optional[str] = None
    is_globally_enabled: bool
    health_status: str
    last_health_check: Optional[datetime] = None

    class Config:
        from_attributes = True

class ToolUpdate(BaseModel):
    description: Optional[str] = None
    mcp_server_url: Optional[str] = None
    required_api_key: Optional[str] = None
    is_globally_enabled: Optional[bool] = None
    health_status: Optional[str] = None


# --- Plugin Marketplace Schemas ---
class PluginOut(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    author: Optional[str] = None
    version: Optional[str] = None
    mcp_server_url: Optional[str] = None
    category: Optional[str] = None
    downloads: int
    rating: float
    is_published: bool
    created_at: datetime

    class Config:
        from_attributes = True

class PluginCreate(BaseModel):
    name: str
    description: str
    mcp_server_url: str
    category: str


# --- Discovery Run Schemas ---
class RunOut(BaseModel):
    id: str
    user_id: str
    icp_config_id: str
    status: str
    current_agent: Optional[str] = None
    companies_found: int
    contacts_found: int
    prospects_approved: int
    llm_tokens_used: int
    excel_file_path: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


# --- Company & Contact Schemas ---
class CompanyOut(BaseModel):
    id: str
    run_id: str
    name: str
    domain: Optional[str] = None
    industry: Optional[str] = None
    employee_count: Optional[int] = None
    hq_location: Optional[str] = None
    funding_stage: Optional[str] = None
    funding_amount: Optional[int] = None
    tech_stack: List[str]
    linkedin_url: Optional[str] = None
    website: Optional[str] = None
    trigger_type: Optional[str] = None
    trigger_description: Optional[str] = None
    icp_score: int
    confidence_score: float

    class Config:
        from_attributes = True

class ContactOut(BaseModel):
    id: str
    company_id: str
    run_id: str
    full_name: Optional[str] = None
    job_title: Optional[str] = None
    seniority: Optional[str] = None
    email: Optional[str] = None
    email_verified: bool
    phone: Optional[str] = None
    linkedin_url: Optional[str] = None
    recent_activity: List[str]

    class Config:
        from_attributes = True


# --- Prospect Schemas ---
class ProspectOut(BaseModel):
    id: str
    run_id: str
    company_id: str
    contact_id: str
    status: str
    executive_summary: Optional[str] = None
    outreach_angle: Optional[str] = None
    next_best_action: Optional[str] = None
    suggested_subject_line: Optional[str] = None
    icp_match_reasons: List[str]
    reviewer_notes: Optional[str] = None
    reviewed_by: Optional[str] = None
    reviewed_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True

class ProspectUpdate(BaseModel):
    status: Optional[str] = None
    reviewer_notes: Optional[str] = None
    executive_summary: Optional[str] = None
    outreach_angle: Optional[str] = None
    next_best_action: Optional[str] = None
    suggested_subject_line: Optional[str] = None


# --- DeepEval Quality Check Schemas ---
class EvalResultOut(BaseModel):
    id: str
    run_id: str
    agent_name: Optional[str] = None
    faithfulness_score: float
    relevancy_score: float
    hallucination_score: float
    contextual_precision: float
    overall_score: float
    eval_details: Optional[Dict[str, Any]] = None
    created_at: datetime

    class Config:
        from_attributes = True
