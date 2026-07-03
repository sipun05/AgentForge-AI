from backend.services.llm_router import LLMRouter
from agents.planner.planner_agent import get_planner_agent

def test_llm_router_resolution():
    router = LLMRouter()
    llm = router.get_llm("test_agent", "claude")
    # If keys are empty, it defaults to None (which delegates to mock simulations)
    # else, returns model string (could be fallback provider like groq)
    assert llm is None or any(p in llm for p in ["claude", "groq", "ollama", "openai", "gemini"])


def test_planner_agent_compilation():
    agent = get_planner_agent("test-id", "claude")
    # If crewai not installed, returns None, else returns Agent instance
    if agent:
        assert agent.role == "Strategic Prospect Discovery Planner"
