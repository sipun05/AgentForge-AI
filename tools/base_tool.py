from typing import Any, Optional

# Attempt imports for BaseTool
try:
    from crewai.tools import BaseTool
except ImportError:
    try:
        from crewai_tools import BaseTool
    except ImportError:
        # Mock BaseTool implementation if CrewAI packages are completely absent
        class BaseTool:
            name: str = ""
            description: str = ""
            def __init__(self, *args, **kwargs):
                pass
            def _run(self, *args, **kwargs):
                pass

from backend.services.tool_registry import ToolRegistryService

class BaseAgentTool(BaseTool):
    """Parent tool class enforcing global and agent-specific registry access checks."""
    
    registry_name: str = ""
    agent_config_id: Optional[str] = None

    def _run(self, *args: Any, **kwargs: Any) -> Any:
        # Check permissions in database tool registry
        service = ToolRegistryService()
        if self.registry_name:
            available = service.is_tool_available(self.agent_config_id, self.registry_name)
            if not available:
                print(f"[REGISTRY ALERT] Tool '{self.registry_name}' is disabled in registry. Triggering mock fallback...")
                return self._fallback_run(*args, **kwargs)
                
        try:
            # Run the actual tool implementation
            return self._execute_tool_logic(*args, **kwargs)
        except Exception as e:
            print(f"[TOOL ERROR] Failure in '{self.registry_name}': {str(e)}")
            return self._fallback_run(*args, **kwargs)

    def _execute_tool_logic(self, *args: Any, **kwargs: Any) -> Any:
        """To be overridden by individual tools."""
        raise NotImplementedError("Subclasses must write their own _execute_tool_logic method.")

    def _fallback_run(self, *args: Any, **kwargs: Any) -> Any:
        """Fallback mock return values to preserve run execution when tool is disabled."""
        return "Service currently unavailable or disabled in registry. Graceful mock fallback activated."
