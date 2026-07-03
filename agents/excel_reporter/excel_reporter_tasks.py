def get_excel_reporter_task(agent, run_id: str):
    """Generates the Excel compilation and formatting task."""
    try:
        from crewai import Task
        return Task(
            description=(
                f"Compile the list of prospects into a styled Excel workbook for run {run_id}. "
                "Include four sheets: Prospects Overview (with conditional formatting), Contacts (with email/linkedin hyperlinks), Outreach Plan, and Analytics (with charts)."
            ),
            expected_output="The generated Excel file path saved under the exports directory.",
            agent=agent
        )
    except ImportError:
        return None
