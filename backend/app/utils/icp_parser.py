import re
import json
from typing import Dict, Any, List
from backend.app.agents.crew import get_routed_llm

def parse_icp_text(description: str) -> Dict[str, Any]:
    """Parses a natural language description of an ICP into structured settings, 
    raising clarifications/doubts if information is missing or ambiguous."""
    
    # 1. Start with structured fallback defaults (regex/heuristics)
    parsed = {
        "name": "Parsed ICP Profile",
        "min_size": 50,
        "max_size": 500,
        "industries": "",
        "triggers": "Funding, Hiring",
        "personas": "",
        "geography": "United States",
        "funding_stages": "Series A, Series B",
        "tech_stack": "",
        "icp_score_threshold": 60,
        "clarifications": []
    }
    
    # Detect title/name hints
    if len(description.split()) > 3:
        words = description.split()[:4]
        parsed["name"] = f"ICP: {' '.join(words)}..."
        
    # Heuristic: Extract numbers for size range
    # e.g., "50-200 employees", "100 to 500 people"
    size_matches = re.findall(r'(\d+)\s*(?:-|to)\s*(\d+)\s*(?:employees|people|workers|members|staff)?', description, re.IGNORECASE)
    if size_matches:
        parsed["min_size"] = int(size_matches[0][0])
        parsed["max_size"] = int(size_matches[0][1])
    else:
        # Check for single number like "more than 100", "over 50"
        single_match = re.findall(r'(?:over|above|more than|>)\s*(\d+)', description, re.IGNORECASE)
        if single_match:
            parsed["min_size"] = int(single_match[0])
            parsed["max_size"] = int(single_match[0]) * 5
        else:
            parsed["clarifications"].append("What is the target employee headcount range (e.g. 50-500 employees)?")

    # Heuristic: Extract Geographies
    geos = []
    if re.search(r'\b(us|usa|united states|america)\b', description, re.IGNORECASE):
        geos.append("United States")
    if re.search(r'\b(uk|united kingdom|britain)\b', description, re.IGNORECASE):
        geos.append("United Kingdom")
    if re.search(r'\b(canada|canadian)\b', description, re.IGNORECASE):
        geos.append("Canada")
    if re.search(r'\b(europe|eu)\b', description, re.IGNORECASE):
        geos.append("Europe")
    if geos:
        parsed["geography"] = ", ".join(geos)
    else:
        parsed["clarifications"].append("Which target geographies/countries should I focus on?")

    # Heuristic: Extract Industries
    industries = []
    if re.search(r'\bsaas\b', description, re.IGNORECASE):
        industries.append("SaaS")
    if re.search(r'\b(devops|infrastructure|cloud)\b', description, re.IGNORECASE):
        industries.append("DevOps")
    if re.search(r'\b(fintech|finance|banking)\b', description, re.IGNORECASE):
        industries.append("FinTech")
    if re.search(r'\b(hr|recruitment|talent)\b', description, re.IGNORECASE):
        industries.append("HR Tech")
    if re.search(r'\b(cybersecurity|security)\b', description, re.IGNORECASE):
        industries.append("Cybersecurity")
    if re.search(r'\b(ai|artificial intelligence|machine learning|ml)\b', description, re.IGNORECASE):
        industries.append("AI")
    
    if industries:
        parsed["industries"] = ", ".join(industries)
    else:
        # Grab any words preceding "companies" or "startups" as fallback industry
        match = re.search(r'([\w\s\-]+)\s+(?:companies|startups|firms|businesses)', description, re.IGNORECASE)
        if match and match.group(1).strip():
            parsed["industries"] = match.group(1).strip()
        else:
            parsed["clarifications"].append("What target industries or sectors should I scan?")

    # Heuristic: Extract Personas (Job Titles)
    personas = []
    if re.search(r'\b(cto|chief technology officer)\b', description, re.IGNORECASE):
        personas.append("CTO")
    if re.search(r'\b(vp|head of)\s+(?:eng|engineering)\b', description, re.IGNORECASE):
        personas.append("VP of Engineering")
    if re.search(r'\b(vp|head of|director)\s+(?:hr|human resources|recruitment|talent)\b', description, re.IGNORECASE):
        personas.append("VP of HR")
    if re.search(r'\b(vp|head of|director)\s+(?:sales|revenue|cro)\b', description, re.IGNORECASE):
        personas.append("VP of Sales")
    
    if personas:
        parsed["personas"] = ", ".join(personas)
    else:
        # Fallback keyword match
        roles_match = re.findall(r'(?:target|find|outreach to)\s+([\w\s]+?)(?:\bco\b|\bat\b|in\b|\bwith\b|\bthat\b|\.|\,|$)', description, re.IGNORECASE)
        if roles_match and roles_match[0].strip():
            parsed["personas"] = roles_match[0].strip()
        else:
            parsed["clarifications"].append("Who are the target decision-maker personas/job titles (e.g. VP Sales, CTO)?")

    # Heuristic: Tech Stack
    techs = []
    for tech_kw in ["react", "python", "aws", "kubernetes", "node", "typescript", "golang", "java"]:
        if re.search(rf'\b{tech_kw}\b', description, re.IGNORECASE):
            techs.append(tech_kw.capitalize())
    if techs:
        parsed["tech_stack"] = ", ".join(techs)

    # Heuristic: Funding Stages
    stages = []
    if re.search(r'\bseed\b', description, re.IGNORECASE):
        stages.append("Seed")
    if re.search(r'\bseries a\b', description, re.IGNORECASE):
        stages.append("Series A")
    if re.search(r'\bseries b\b', description, re.IGNORECASE):
        stages.append("Series B")
    if re.search(r'\bseries c\b', description, re.IGNORECASE):
        stages.append("Series C")
    if stages:
        parsed["funding_stages"] = ", ".join(stages)

    # Heuristic: Triggers
    trig_events = []
    if re.search(r'\b(funding|funded|raise|raised|capital)\b', description, re.IGNORECASE):
        trig_events.append("Funding Surges")
    if re.search(r'\b(hiring|hired|recruiting|scale team)\b', description, re.IGNORECASE):
        trig_events.append("Hiring Surges")
    if re.search(r'\b(launch|launched|release|released|product)\b', description, re.IGNORECASE):
        trig_events.append("Product Launches")
    if trig_events:
        parsed["triggers"] = ", ".join(trig_events)

    # 2. Try to refine using LLM if available
    llm = get_routed_llm()
    if llm is not None:
        try:
            prompt = f"""You are a B2B sales intelligence parsing assistant. Parse the following description of an Ideal Customer Profile (ICP) into a structured JSON dictionary.

Description:
"{description}"

Existing Heuristic Extraction (use this as a base, but correct/refine if needed):
{json.dumps(parsed, indent=2)}

You MUST output exactly a JSON code block matching this structure:
{{
  "name": "...",
  "min_size": 50,
  "max_size": 500,
  "industries": "SaaS, DevOps",
  "triggers": "Funding, Hiring",
  "personas": "VP HR, CTO",
  "geography": "United States",
  "funding_stages": "Series A",
  "tech_stack": "React",
  "icp_score_threshold": 60,
  "clarifications": [
     "question 1 if any key field like size, geography, or persona was missing or vague",
     "question 2"
  ]
}}

Ensure "clarifications" lists specific, polite follow-up questions if details about headcount, locations, job titles, or industries were missing or ambiguous in the original description. If all important fields are complete, leave "clarifications" as an empty list. Do not add any conversational text, output ONLY valid JSON.
"""
            response = llm.invoke(prompt)
            text = response.content if hasattr(response, 'content') else str(response)
            # Find json substring
            start_idx = text.find("{")
            end_idx = text.rfind("}") + 1
            if start_idx != -1 and end_idx != -1:
                parsed_llm = json.loads(text[start_idx:end_idx])
                if isinstance(parsed_llm, dict):
                    # Ensure safety of critical fields
                    for key in ["name", "min_size", "max_size", "industries", "triggers", "personas", "geography", "funding_stages", "tech_stack", "icp_score_threshold", "clarifications"]:
                        if key in parsed_llm:
                            parsed[key] = parsed_llm[key]
        except Exception:
            pass  # Fall back to heuristic defaults if LLM errors

    # Clean up empty strings or none types
    for k, v in parsed.items():
        if v is None:
            parsed[k] = ""
            
    return parsed
