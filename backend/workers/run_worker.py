from agents.crew_manager import run_agentic_pipeline

def start_agent_discovery_pipeline(run_id: str):
    """Entry point for the background task worker to execute discovery loops."""
    print(f"[WORKER] Commencing background execution for Discovery Job Run #{run_id}...")
    try:
        run_agentic_pipeline(run_id)
        print(f"[WORKER] Background execution complete for Run #{run_id}.")
    except Exception as e:
        print(f"[WORKER ERROR] Sprints execution failed: {str(e)}")
