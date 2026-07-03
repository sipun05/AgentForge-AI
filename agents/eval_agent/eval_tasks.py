def get_eval_task(agent):
    """Generates the quality evaluation task."""
    try:
        from crewai import Task
        return Task(
            description=(
                "Score and evaluate each agent's findings and outreach drafts. "
                "Calculate faithfulness, answer relevancy, hallucination, and contextual precision scores."
            ),
            expected_output="A structured list of quality evaluations metrics results for the run.",
            agent=agent
        )
    except ImportError:
        return None
