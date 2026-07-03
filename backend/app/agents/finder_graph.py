from typing import TypedDict, Dict, Any, List
from langgraph.graph import StateGraph, END
import json

class FinderState(TypedDict):
    industries: List[str]
    min_size: int
    max_size: int
    companies: List[Dict[str, Any]]
    attempts: int
    query: str

def fetch_companies_node(state: FinderState) -> Dict[str, Any]:
    from backend.app.agents.tools import search_web_tool
    # Try searching for target SaaS companies matching industries
    industry_query = " ".join(state["industries"]) if isinstance(state["industries"], list) else str(state["industries"])
    query = f"B2B {industry_query} companies site list"
    companies = list(state.get("companies", []))
    try:
        res_str = search_web_tool(query)
        results = json.loads(res_str)
        if results and isinstance(results, list):
            for r in results:
                name = r.get("title", "").split("-")[0].strip()
                # Simple deduplication
                if not any(c.get("name") == name for c in companies):
                    companies.append({
                        "name": name,
                        "website": r.get("url", ""),
                        "description": r.get("description", ""),
                        "employee_count": 100 # default fallback
                    })
    except Exception:
        pass
    return {
        "companies": companies,
        "attempts": state["attempts"] + 1,
        "query": query
    }

def filter_by_size_node(state: FinderState) -> Dict[str, Any]:
    companies = state.get("companies", [])
    filtered = []
    min_size = state.get("min_size", 50)
    max_size = state.get("max_size", 500)
    for c in companies:
        size = c.get("employee_count", 100)
        if min_size <= size <= max_size:
            filtered.append(c)
    return {
        "companies": filtered
    }

def should_end_finder(state: FinderState) -> str:
    # If we found enough companies or reached max attempts, end graph execution
    if len(state.get("companies", [])) >= 3:
        return "end"
    if state.get("attempts", 0) >= 2:
        return "end"
    return "fetch"

# Build Finder Graph
finder_builder = StateGraph(FinderState)
finder_builder.add_node("fetch", fetch_companies_node)
finder_builder.add_node("filter", filter_by_size_node)

finder_builder.set_entry_point("fetch")
finder_builder.add_edge("fetch", "filter")
finder_builder.add_conditional_edges(
    "filter",
    should_end_finder,
    {
        "fetch": "fetch",
        "end": END
    }
)
finder_graph = finder_builder.compile()

def run_finder_workflow(industries: List[str], min_size: int, max_size: int) -> List[Dict[str, Any]]:
    initial_state = {
        "industries": industries,
        "min_size": min_size,
        "max_size": max_size,
        "companies": [],
        "attempts": 0,
        "query": ""
    }
    try:
        final_state = finder_graph.invoke(initial_state)
        return final_state.get("companies", [])
    except Exception:
        return []
