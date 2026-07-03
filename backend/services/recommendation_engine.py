from typing import List, Dict, Any

class RecommendationEngine:
    """Core AI Recommendation Engine that analyzes ICP targets and recommends agent workflows & tools."""
    
    def recommend_setup(
        self,
        name: str,
        industries: List[str],
        triggers: List[str],
        personas: List[str],
        size_min: int,
        size_max: int
    ) -> Dict[str, Any]:
        suggested_tools = ["Brave Search"]
        
        # Determine tools based on target segments
        if any(ind.lower() in ["saas", "fintech", "cybersecurity", "devops"] for ind in industries):
            suggested_tools.append("Firecrawl Scraper")
            
        suggested_tools.append("Apollo Search")
        
        if "Hiring Surge" in triggers or "Series A Funding" in triggers:
            suggested_tools.append("Slack Notifications")
            
        # Recommend hierarchical flow diagram
        workflow = "Planner Manager ➡️ Web Monitor ➡️ Company Finder ➡️ Company Validator ➡️ Contact Finder ➡️ Contact Enricher ➡️ Summarizer ➡️ Excel Exporter ➡️ QA Evaluator"
        
        reasoning = (
            f"To source leads matching '{name}' ({size_min}-{size_max} employees), "
            f"we suggest using a sequential 9-agent CrewAI pipeline. Since the target industries contain {', '.join(industries)}, "
            f"scraping company websites via Firecrawl is recommended to verify SaaS solutions before Apollo enrichment."
        )
        
        return {
            "workflow_suggestion": workflow,
            "tools_suggestion": suggested_tools,
            "reasoning": reasoning
        }
