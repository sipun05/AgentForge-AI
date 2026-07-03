from backend.services.llm_router import LLMRouter

def get_summary_agent(agent_config_id: str, llm_provider: str = "claude"):
    router = LLMRouter()
    llm = router.get_llm("summary", llm_provider)
    
    try:
        from crewai import Agent
        return Agent(
            role="Prospect Intelligence Summarizer",
            goal="Analyze the validated target company and its contacts to compile an executive summary, outreach angle, and Next Best Action.",
            backstory="Professional copywriting coach who drafts high-converting outbound sequences and sales pitches.",
            verbose=True,
            llm=llm
        )
    except ImportError:
        return None
