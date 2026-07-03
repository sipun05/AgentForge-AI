from backend.core.database import SessionLocal
from backend.models.tool_registry import ToolRegistry
from backend.models.agent_config import AgentToolSettings

class ToolRegistryService:
    """Service to check global and per-agent tool enablement in database registry."""
    
    def is_tool_available(self, agent_config_id: str, tool_name: str) -> bool:
        db = SessionLocal()
        try:
            # 1. Verify global registry status
            tool = db.query(ToolRegistry).filter(ToolRegistry.name == tool_name).first()
            if not tool or not tool.is_globally_enabled:
                return False
                
            # 2. Verify agent-specific tool override
            setting = db.query(AgentToolSettings).filter(
                AgentToolSettings.agent_config_id == agent_config_id,
                AgentToolSettings.tool_name == tool_name
            ).first()
            
            if setting:
                return setting.is_enabled
                
            # Default to enabled if tool is registered globally and no override exists
            return True
        except Exception:
            return False
        finally:
            db.close()
