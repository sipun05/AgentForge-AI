def get_contact_finder_task(agent, personas: str):
    """Generates the decision maker search task."""
    try:
        from crewai import Task
        return Task(
            description=f"Identify decision makers matching personas: ({personas}) at the validated target companies. Find 2-3 contacts per company.",
            expected_output="A structured list containing Full Name, Job Title, Seniority, and LinkedIn URL for each contact found.",
            agent=agent
        )
    except ImportError:
        return None
