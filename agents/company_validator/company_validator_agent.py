from backend.services.llm_router import LLMRouter
from tools.brave_search_tool import BraveSearchTool
from tools.firecrawl_tool import FirecrawlTool

def get_company_validator_agent(agent_config_id: str, llm_provider: str = "claude"):
    router = LLMRouter()
    llm = router.get_llm("company_validator", llm_provider)
    
    brave_tool = BraveSearchTool(agent_config_id=agent_config_id)
    firecrawl_tool = FirecrawlTool(agent_config_id=agent_config_id)
    
    try:
        from crewai import Agent
        return Agent(
            role="Company Validation Expert",
            goal="Verify target company legal details, corporate headquarters locations, actual headcount ranges, and validate their product fits.",
            backstory="Detail-oriented digital auditor checking domain records and products to filter out low-match outliers.",
            verbose=True,
            llm=llm,
            tools=[firecrawl_tool, brave_tool]
        )
    except ImportError:
        return None
