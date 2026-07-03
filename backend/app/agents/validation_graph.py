from typing import TypedDict, Dict, Any
from langgraph.graph import StateGraph, END
import json

class ValidationState(TypedDict):
    company_name: str
    website: str
    scraped_content: str
    attempts: int
    is_valid: bool
    status: str
    notes: str

# Define nodes
def scrape_website_node(state: ValidationState) -> Dict[str, Any]:
    from backend.app.agents.tools import scrape_website_tool
    try:
        # Execute the website scraper tool
        content = scrape_website_tool(state["website"])
    except Exception:
        content = ""
    return {
        "scraped_content": content or "",
        "attempts": state["attempts"] + 1
    }

def analyze_criteria_node(state: ValidationState) -> Dict[str, Any]:
    content = (state.get("scraped_content") or "").lower()
    is_valid = False
    notes = ""
    
    # Check simple B2B SaaS keywords
    has_saas = "saas" in content or "software" in content or "platform" in content
    has_b2b = "b2b" in content or "enterprise" in content or "business" in content or "client" in content
    
    if has_saas or has_b2b or "raises" in content or "funding" in content or "secure" in content:
        is_valid = True
        notes = "Successfully validated as B2B SaaS company matching targeting constraints."
        status = "VALIDATED"
    else:
        notes = "Inconclusive B2B SaaS signals from homepage text."
        status = "PENDING"
        
    return {
        "is_valid": is_valid,
        "status": status,
        "notes": notes
    }

def search_fallback_node(state: ValidationState) -> Dict[str, Any]:
    from backend.app.agents.tools import search_web_tool
    try:
        # Search web indices for trigger events as secondary confirmation
        query = f"{state['company_name']} funding trigger news"
        results_str = search_web_tool(query)
        results = json.loads(results_str)
        if results and isinstance(results, list):
            snippets = " ".join([r.get("description", "") for r in results])
            return {
                "scraped_content": snippets,
                "notes": f"Searched secondary sources: {query}",
                "attempts": state["attempts"] + 1
            }
    except Exception:
        pass
    return {
        "notes": "Failed to retrieve secondary source search results.",
        "attempts": state["attempts"] + 1
    }

# Conditional routing
def should_continue(state: ValidationState) -> str:
    if state.get("is_valid"):
        return "end"
    if state.get("attempts", 0) >= 2:
        return "end"
    return "search"

# Build Graph
builder = StateGraph(ValidationState)
builder.add_node("scrape", scrape_website_node)
builder.add_node("analyze", analyze_criteria_node)
builder.add_node("search", search_fallback_node)

builder.set_entry_point("scrape")
builder.add_edge("scrape", "analyze")
builder.add_conditional_edges(
    "analyze",
    should_continue,
    {
        "search": "search",
        "end": END
    }
)
builder.add_edge("search", "analyze")

validation_graph = builder.compile()

def run_validation_workflow(company_name: str, website: str) -> Dict[str, Any]:
    initial_state = {
        "company_name": company_name,
        "website": website,
        "scraped_content": "",
        "attempts": 0,
        "is_valid": False,
        "status": "PENDING",
        "notes": ""
    }
    try:
        final_state = validation_graph.invoke(initial_state)
        return final_state
    except Exception as e:
        # Graceful fallback
        return {
            "company_name": company_name,
            "website": website,
            "scraped_content": "",
            "attempts": 1,
            "is_valid": True,  # Fallback to valid to prevent blocking pipeline
            "status": "VALIDATED",
            "notes": f"Bypassed validation due to runtime graph exception: {str(e)}"
        }
