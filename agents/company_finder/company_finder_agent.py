from backend.services.llm_router import LLMRouter
from tools.brave_search_tool import BraveSearchTool
from tools.firecrawl_tool import FirecrawlTool

def get_company_finder_agent(agent_config_id: str, llm_provider: str = "claude"):
    router = LLMRouter()
    llm = router.get_llm("company_finder", llm_provider)
    
    brave_tool = BraveSearchTool(agent_config_id=agent_config_id)
    firecrawl_tool = FirecrawlTool(agent_config_id=agent_config_id)
    
    try:
        from crewai import Agent
        return Agent(
            role="ICP Matching Specialist",
            goal="Identify companies matching ICP criteria and compute a score from 0 to 100 based on fit parameters.",
            backstory="Experienced sales operations analyst skilled in evaluating SaaS companies against headcount and industry criteria.",
            verbose=True,
            llm=llm,
            tools=[brave_tool, firecrawl_tool]
        )
    except ImportError:
        return None
