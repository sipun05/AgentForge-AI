# Register all models on the shared declarative Base
from backend.models.user import User, ICPConfig
from backend.models.run import Run, AgentLog
from backend.models.company import Company
from backend.models.contact import Contact
from backend.models.prospect import Prospect
from backend.models.agent_config import AgentConfig, AgentToolSettings
from backend.models.tool_registry import ToolRegistry
from backend.models.plugin import Plugin
from backend.models.eval_result import EvalResult
