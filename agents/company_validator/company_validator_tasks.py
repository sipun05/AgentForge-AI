def get_company_validator_task(agent):
    """Generates the company details audit and validation task."""
    try:
        from crewai import Task
        return Task(
            description=(
                "Scrape and audit websites of the candidate companies. "
                "Confirm that they match B2B SaaS criteria and triggers. "
                "Discard any candidate company that has an ICP score below 40."
            ),
            expected_output="A list of validated target company profiles including HQ location, tech stack, and trigger verification confidence scores.",
            agent=agent
        )
    except ImportError:
        return None
