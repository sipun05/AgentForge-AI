def get_contact_enricher_task(agent):
    """Generates the data enrichment task."""
    try:
        from crewai import Task
        return Task(
            description=(
                "For each identified contact, search and enrich with: "
                "1. Verified professional business email address.\n"
                "2. Corporate phone number (if available).\n"
                "3. Recent LinkedIn activity topics (last 3 posts topics) and connection counts."
            ),
            expected_output="Fully enriched contact profiles with verified email boxes, phone numbers, and LinkedIn connection statistics.",
            agent=agent
        )
    except ImportError:
        return None
