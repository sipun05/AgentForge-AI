def get_web_monitor_task(agent, triggers: str, geography: str):
    """Generates the trigger scanning task for the Web Monitor Agent."""
    try:
        from crewai import Task
        return Task(
            description=f"Search for recent trigger events: ({triggers}) in {geography} relating to B2B SaaS companies.",
            expected_output="A JSON-formatted list of 3-5 high-potential trigger events containing company_name, trigger_type, source_url, and date.",
            agent=agent
        )
    except ImportError:
        return None
