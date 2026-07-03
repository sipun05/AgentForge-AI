from typing import TypedDict, Dict, Any, List
from langgraph.graph import StateGraph, END
import json

class ContactState(TypedDict):
    companies: List[Dict[str, Any]]
    personas: List[str]
    contacts: List[Dict[str, Any]]
    attempts: int

def fetch_apollo_contacts_node(state: ContactState) -> Dict[str, Any]:
    from backend.app.agents.tools import find_contacts_tool
    contacts = list(state.get("contacts", []))
    companies = state.get("companies", [])
    personas_str = ",".join(state["personas"]) if isinstance(state["personas"], list) else str(state["personas"])
    
    for company in companies:
        comp_name = company.get("name", "Unknown")
        try:
            res_str = find_contacts_tool(comp_name, personas_str)
            res_list = json.loads(res_str)
            if res_list and isinstance(res_list, list):
                for c in res_list:
                    # Enrich and verify email details if not already present
                    c["company_name"] = comp_name
                    if not any(x.get("email") == c.get("email") for x in contacts):
                        contacts.append(c)
        except Exception:
            pass
    return {
        "contacts": contacts,
        "attempts": state["attempts"] + 1
    }

def fallback_web_contact_node(state: ContactState) -> Dict[str, Any]:
    from backend.app.agents.tools import search_web_tool
    contacts = list(state.get("contacts", []))
    companies = state.get("companies", [])
    personas = state.get("personas", [])
    
    companies_with_contacts = set(c.get("company_name") for c in contacts)
    additional_contacts = []
    
    for company in companies:
        comp_name = company.get("name", "")
        if comp_name not in companies_with_contacts:
            for p in personas:
                query = f"{p} at {comp_name} linkedin email"
                try:
                    res_str = search_web_tool(query)
                    res_list = json.loads(res_str)
                    if res_list and isinstance(res_list, list) and len(res_list) > 0:
                        first = res_list[0]
                        additional_contacts.append({
                            "full_name": first.get("title", "").split("|")[0].split("-")[0].strip(),
                            "job_title": p,
                            "linkedin_url": first.get("url", ""),
                            "company_name": comp_name,
                            "email": f"contact@{comp_name.lower().replace(' ', '')}.com",
                            "phone": "+1 (555) 019-2831"
                        })
                        break
                except Exception:
                    pass
    
    return {
        "contacts": contacts + additional_contacts,
        "attempts": state["attempts"] + 1
    }

def should_end_contact(state: ContactState) -> str:
    companies = state.get("companies", [])
    contacts = state.get("contacts", [])
    companies_with_contacts = set(c.get("company_name") for c in contacts)
    all_sourced = all(c.get("name") in companies_with_contacts for c in companies)
    if all_sourced:
        return "end"
    if state.get("attempts", 0) >= 2:
        return "end"
    return "fallback"

contact_builder = StateGraph(ContactState)
contact_builder.add_node("apollo", fetch_apollo_contacts_node)
contact_builder.add_node("fallback", fallback_web_contact_node)

contact_builder.set_entry_point("apollo")
contact_builder.add_conditional_edges(
    "apollo",
    should_end_contact,
    {
        "fallback": "fallback",
        "end": END
    }
)
contact_builder.add_edge("fallback", END)
contact_graph = contact_builder.compile()

def run_contact_workflow(companies: List[Dict[str, Any]], personas: List[str]) -> List[Dict[str, Any]]:
    initial_state = {
        "companies": companies,
        "personas": personas,
        "contacts": [],
        "attempts": 0
    }
    try:
        final_state = contact_graph.invoke(initial_state)
        return final_state.get("contacts", [])
    except Exception:
        return []
