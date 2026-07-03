from backend.services.llm_router import LLMRouter
from tools.excel_tool import ExcelTool

def get_excel_reporter_agent(agent_config_id: str, llm_provider: str = "claude"):
    router = LLMRouter()
    llm = router.get_llm("excel_reporter", llm_provider)
    
    excel_tool = ExcelTool(agent_config_id=agent_config_id)
    
    try:
        from crewai import Agent
        return Agent(
            role="Data Export Specialist",
            goal="Write compiled approved prospect lists to formatted multi-sheet Excel files.",
            backstory="Expert spreadsheet automations engineer specialized in tabular formatting, data charts, and summaries.",
            verbose=True,
            llm=llm,
            tools=[excel_tool]
        )
    except ImportError:
        return None
