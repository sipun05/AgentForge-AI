from backend.services.llm_router import LLMRouter
from tools.apollo_tool import ApolloTool
from tools.linkedin_tool import LinkedInTool

def get_contact_finder_agent(agent_config_id: str, llm_provider: str = "claude"):
    router = LLMRouter()
    llm = router.get_llm("contact_finder", llm_provider)
    
    apollo_tool = ApolloTool(agent_config_id=agent_config_id)
    linkedin_tool = LinkedInTool(agent_config_id=agent_config_id)
    
    try:
        from crewai import Agent
        return Agent(
            role="Decision Maker Identification Expert",
            role_description="You are an expert sales intelligence sourcer who finds the exact decision-maker names.",
            goal="Identify contact profiles matching targeted job personas at validated companies.",
            backstory="Professional lead sourcer specializing in organizational hierarchy scans and staffing databases.",
            verbose=True,
            llm=llm,
            tools=[apollo_tool, linkedin_tool]
        )
    except ImportError:
        return None
