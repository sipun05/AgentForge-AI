def get_summary_task(agent):
    """Generates the outbound sales personalization and summary task."""
    try:
        from crewai import Task
        return Task(
            description=(
                "For each prospect (company + contact combo), generate:\n"
                "1. Executive summary (exactly 3 sentences).\n"
                "2. Bullet list explaining why they match target ICP.\n"
                "3. Explanation of their business trigger event.\n"
                "4. Recommended outreach strategy and suggested email subject line.\n"
                "5. Next Best Action (choose exactly one: 'call', 'email', 'linkedin')."
            ),
            expected_output="A JSON list containing detailed executive summaries, next best actions, and suggested email subject lines for each lead.",
            agent=agent
        )
    except ImportError:
        return None
