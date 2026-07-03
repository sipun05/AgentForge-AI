from backend.services.llm_router import LLMRouter
from tools.brave_search_tool import BraveSearchTool

def get_web_monitor_agent(agent_config_id: str, llm_provider: str = "claude"):
    router = LLMRouter()
    llm = router.get_llm("web_monitor", llm_provider)
    
    # Initialize Brave Search tool with this agent's config ID
    brave_tool = BraveSearchTool(agent_config_id=agent_config_id)
    
    try:
        from crewai import Agent
        return Agent(
            role="Business Signal Intelligence Analyst",
            goal="Monitor web sources for configurable business triggers (funding, hiring surges, expansions).",
            backstory="Expert market researcher skilled at scanning search results for corporate trigger events and funding rounds.",
            verbose=True,
            llm=llm,
            tools=[brave_tool]
        )
    except ImportError:
        return None
