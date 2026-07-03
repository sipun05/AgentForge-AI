from backend.services.llm_router import LLMRouter
from tools.deepeval_tool import DeepEvalTool

def get_eval_agent(agent_config_id: str, llm_provider: str = "claude"):
    router = LLMRouter()
    llm = router.get_llm("eval", llm_provider)
    
    deepeval_tool = DeepEvalTool(agent_config_id=agent_config_id)
    
    try:
        from crewai import Agent
        return Agent(
            role="AI Quality Assurance Analyst",
            goal="Verify all pipeline outputs and calculate quality metrics using DeepEval metrics (faithfulness, relevancy, hallucination, precision).",
            backstory="Experienced QA verification analyst ensuring high quality, grounded, and halluncination-free AI operations.",
            verbose=True,
            llm=llm,
            tools=[deepeval_tool]
        )
    except ImportError:
        return None
