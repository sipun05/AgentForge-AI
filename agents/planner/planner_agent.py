# Planner Agent config
from typing import Dict, Any, List
from backend.services.llm_router import LLMRouter

def get_planner_agent(agent_config_id: str, llm_provider: str = "claude"):
    """Initializes and returns the Planner Manager agent."""
    router = LLMRouter()
    llm = router.get_llm("planner", llm_provider)
    
    # Check if CrewAI is available, else import mock representations
    try:
        from crewai import Agent
        return Agent(
            role="Strategic Prospect Discovery Planner",
            goal="Read the ICP config, understand business triggers, and dynamically decide which agents to activate and in what order.",
            backstory="Expert B2B sales strategist with 20 years of experience orchestrating pipeline operations.",
            verbose=True,
            llm=llm,
            allow_delegation=True
        )
    except ImportError:
        return None
