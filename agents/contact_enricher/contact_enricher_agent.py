from backend.services.llm_router import LLMRouter
from tools.apollo_tool import ApolloTool
from tools.linkedin_tool import LinkedInTool

def get_contact_enricher_agent(agent_config_id: str, llm_provider: str = "claude"):
    router = LLMRouter()
    llm = router.get_llm("contact_enricher", llm_provider)
    
    apollo_tool = ApolloTool(agent_config_id=agent_config_id)
    linkedin_tool = LinkedInTool(agent_config_id=agent_config_id)
    
    try:
        from crewai import Agent
        return Agent(
            role="Contact Intelligence Specialist",
            goal="Enrich contact profiles with verified email addresses, direct lines, and professional activity details.",
            backstory="Data operations specialist with 10 years of experience in lead validation and CRM enrichment.",
            verbose=True,
            llm=llm,
            tools=[apollo_tool, linkedin_tool]
        )
    except ImportError:
        return None
