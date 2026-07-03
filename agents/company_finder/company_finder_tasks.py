def get_company_finder_task(agent, industries: str, min_size: int, max_size: int):
    """Generates the company matching and scoring task."""
    try:
        from crewai import Task
        return Task(
            description=(
                f"Sift through company signals and identify B2B companies in sectors ({industries}) "
                f"with employee sizes between {min_size} and {max_size}. Calculate an ICP score (0-100) "
                f"based on: employee match (25 pts), industry match (25 pts), geography (20 pts), funding stage (15 pts), and tech stack (15 pts)."
            ),
            expected_output="A structured list containing Company Name, Website, employee count, and calculated icp_score with match reasons.",
            agent=agent
        )
    except ImportError:
        return None
