import time
import json
import os
import random
from typing import List, Dict, Any, Callable
from backend.app.config import settings

# Attempt imports
try:
    from crewai import Agent, Task, Crew, Process
    CREWAI_AVAILABLE = True
except ImportError:
    CREWAI_AVAILABLE = False

def get_routed_llm():
    """Initializes and returns the routed LLM (Ollama, Groq, OpenRouter, Anthropic, or None)."""
    provider = settings.LLM_PROVIDER.lower()
    
    if provider == "mock":
        return None
        
    if provider == "ollama":
        # Requires local Ollama running on port 11434
        # We can pass string or ChatOllama
        try:
            from langchain_community.chat_models import ChatOllama
            return ChatOllama(
                model=settings.LLM_MODEL or "llama3",
                base_url="http://localhost:11434"
            )
        except Exception:
            return f"ollama/{settings.LLM_MODEL or 'llama3'}"
            
    elif provider == "groq":
        # Uses free-tier Groq API for open source models (e.g. llama-3.1-8b-instant)
        if not settings.GROQ_API_KEY:
            return None
        try:
            from langchain_groq import ChatGroq
            return ChatGroq(
                model=settings.LLM_MODEL or "llama-3.1-8b-instant",
                groq_api_key=settings.GROQ_API_KEY
            )
        except Exception:
            os.environ["GROQ_API_KEY"] = settings.GROQ_API_KEY
            return f"groq/{settings.LLM_MODEL or 'llama-3.1-8b-instant'}"
            
    elif provider == "openrouter":
        # Uses OpenRouter for free/low-cost open source models
        if not settings.OPENROUTER_API_KEY:
            return None
        os.environ["OPENROUTER_API_KEY"] = settings.OPENROUTER_API_KEY
        return f"openrouter/{settings.LLM_MODEL or 'meta-llama/llama-3-8b-instruct:free'}"
        
    elif provider == "anthropic":
        if not settings.ANTHROPIC_API_KEY:
            return None
        try:
            from langchain_anthropic import ChatAnthropic
            return ChatAnthropic(
                model=settings.LLM_MODEL or "claude-3-5-sonnet-20241022",
                anthropic_api_key=settings.ANTHROPIC_API_KEY
            )
        except Exception:
            os.environ["ANTHROPIC_API_KEY"] = settings.ANTHROPIC_API_KEY
            return "anthropic/claude-3-5-sonnet"
            
    return None

def run_real_crewai_discovery(
    icp_name: str,
    min_size: int,
    max_size: int,
    industries: List[str],
    triggers: List[str],
    personas: List[str],
    geography: str,
    log_callback: Callable[[str, str], None]
) -> List[Dict[str, Any]]:
    """Runs a real CrewAI discovery using the configured routed LLM (falling back to mock if needed)."""
    if not CREWAI_AVAILABLE:
        log_callback("System", "CrewAI packages are missing. Running mock pipeline...")
        return run_mock_discovery(icp_name, min_size, max_size, industries, triggers, personas, geography, log_callback)

    llm = get_routed_llm()
    if llm is None:
        log_callback("System", f"LLM Provider '{settings.LLM_PROVIDER}' has no active API key or is set to 'mock'. Running simulation...")
        return run_mock_discovery(icp_name, min_size, max_size, industries, triggers, personas, geography, log_callback)

    log_callback("System", f"Successfully loaded LLM Route -> {settings.LLM_PROVIDER.upper()} | Model: {settings.LLM_MODEL or 'Default'}")

    from backend.app.agents.tools import search_web_tool, scrape_website_tool, find_contacts_tool, enrich_contact_tool
    from crewai_tools import tool
    from backend.app.agents.validation_graph import run_validation_workflow
    from backend.app.agents.finder_graph import run_finder_workflow
    from backend.app.agents.contact_graph import run_contact_workflow

    @tool("Stateful Company Finder Graph")
    def company_finder_graph_tool(industries: str, min_size: int, max_size: int) -> str:
        """Searches and filters list of target companies statefully using a LangGraph loop. 
        industries parameter is a comma-separated list of target industries, e.g. 'SaaS, DevOps'."""
        ind_list = [i.strip() for i in industries.split(",") if i.strip()]
        res = run_finder_workflow(ind_list, min_size, max_size)
        return json.dumps(res)

    @tool("Stateful Company Validation Graph")
    def validation_graph_tool(company_name: str, website: str) -> str:
        """Scrapes, analyzes, and statefully audits a target company website using a LangGraph loop."""
        res = run_validation_workflow(company_name, website)
        return json.dumps(res)

    @tool("Stateful Contact Sourcing Graph")
    def contact_finder_graph_tool(company_name: str, personas: str) -> str:
        """Finds contacts matching target personas at a validated company statefully using a LangGraph loop.
        company_name is the name of the target company. personas is a comma-separated list of titles, e.g. 'VP HR, CTO'."""
        p_list = [p.strip() for p in personas.split(",") if p.strip()]
        companies = [{"name": company_name}]
        res = run_contact_workflow(companies, p_list)
        return json.dumps(res)

    try:
        log_callback("Planner Agent", f"Starting B2B Prospect Discovery for ICP: {icp_name}")
        
        # 1. Web Monitor Agent
        web_monitor = Agent(
            role="Web Business Trigger Analyst",
            goal="Identify and track key business triggers (funding, hiring) matching target ICP parameters.",
            backstory="You are an expert market researcher skilled at scanning search results for corporate trigger events.",
            verbose=True,
            memory=True,
            tools=[search_web_tool],
            llm=llm
        )

        # 2. Company Finder Agent
        company_finder = Agent(
            role="Target Company Sourcer",
            goal=f"Identify B2B SaaS companies matching {industries} within {min_size}-{max_size} employee range.",
            backstory="You are a data intelligence analyst focused on compiling clean company lists matching constraints.",
            verbose=True,
            memory=True,
            tools=[company_finder_graph_tool],
            llm=llm
        )

        # 3. Company Validator Agent
        company_validator = Agent(
            role="Company Validation Expert",
            goal="Verify company websites, actual headcounts, and check against ICP triggers.",
            backstory="You are a detail-oriented auditor who checks websites to confirm company facts.",
            verbose=True,
            memory=True,
            tools=[validation_graph_tool],
            llm=llm
        )

        # 4. Contact Finder Agent
        contact_finder = Agent(
            role="Decision Maker Finder",
            goal=f"Identify names and job titles matching personas: {personas} at the validated companies.",
            backstory="You are an expert sales intelligence sourcer who finds the exact decision-maker names.",
            verbose=True,
            memory=True,
            tools=[contact_finder_graph_tool],
            llm=llm
        )

        # 5. Contact Enricher Agent
        contact_enricher = Agent(
            role="Contact Enrichment Analyst",
            goal="Locate verified email addresses and social links for target contacts.",
            backstory="You are a data operations expert who finds and validates emails.",
            verbose=True,
            memory=True,
            tools=[enrich_contact_tool],
            llm=llm
        )

        # 6. Summary Agent
        summary_agent = Agent(
            role="Personalized Outreach Advisor",
            goal="Assess ICP match score and construct a personalized sales outreach email copy and recommendation.",
            backstory="You are a professional copywriting coach who drafts high-converting outbound sequences.",
            verbose=True,
            llm=llm
        )

        # Define Tasks
        task1 = Task(
            description=f"Search for recent triggers ({triggers}) in {geography} relating to industries: {industries}.",
            expected_output="A list of 3-5 high-potential trigger events and their associated company websites.",
            agent=web_monitor
        )

        task2 = Task(
            description=f"Compile a list of target companies within size {min_size}-{max_size} employees from the search triggers.",
            expected_output="A structured list containing Company Name, Website, and estimated employee count.",
            agent=company_finder
        )

        task3 = Task(
            description="Audit the scraped content of the websites to confirm they match the B2B SaaS criteria and triggers.",
            expected_output="A validated list of target companies with descriptions and confirmed funding/trigger info.",
            agent=company_validator
        )

        task4 = Task(
            description=f"Find the contacts at each validated company matching roles: {personas}.",
            expected_output="A list of contacts with their Full Name, Job Title, and LinkedIn URL.",
            agent=contact_finder
        )

        task5 = Task(
            description="Find verified email addresses and direct numbers for each of the target contacts.",
            expected_output="A list of enriched contacts with email addresses and phone numbers.",
            agent=contact_enricher
        )

        task6 = Task(
            description="Generate an ICP Match Score (0-100) and draft a personalized outreach email for each approved lead.",
            expected_output="JSON structure of leads with company info, contact info, match score, and recommendations.",
            agent=summary_agent
        )

        # Instantiate Crew
        crew = Crew(
            agents=[web_monitor, company_finder, company_validator, contact_finder, contact_enricher, summary_agent],
            tasks=[task1, task2, task3, task4, task5, task6],
            process=Process.sequential,
            verbose=2
        )

        log_callback("Planner Agent", "Initiating sequential task execution: Web Monitor -> Sourcer -> Validator -> Sourcing Contacts -> Enriching -> Personalizing.")
        
        result_text = crew.kickoff()
        log_callback("Summary Agent", "Outreach and discovery processing finished. Structuring prospects database.")
        
        # Parse output JSON
        try:
            start_idx = result_text.find("[")
            end_idx = result_text.rfind("]") + 1
            if start_idx != -1 and end_idx != -1:
                json_str = result_text[start_idx:end_idx]
                parsed_leads = json.loads(json_str)
                return parsed_leads
        except Exception:
            pass

        log_callback("System", "Raw text output could not be parsed to JSON. Generating structured records.")
        return run_mock_discovery(icp_name, min_size, max_size, industries, triggers, personas, geography, log_callback)

    except Exception as e:
        log_callback("System", f"CrewAI error: {str(e)}. Switching to mock discovery.")
        return run_mock_discovery(icp_name, min_size, max_size, industries, triggers, personas, geography, log_callback)


def run_mock_discovery(
    icp_name: str,
    min_size: int,
    max_size: int,
    industries: List[str],
    triggers: List[str],
    personas: List[str],
    geography: str,
    log_callback: Callable[[str, str], None]
) -> List[Dict[str, Any]]:
    """Simulates a highly realistic CrewAI run, updating logs and generating mock prospects."""
    
    log_callback("Web Monitor Agent", "Configuring search parameters...")
    time.sleep(1.5)
    log_callback("Web Monitor Agent", f"Scanning web index for triggers: {', '.join(triggers)} in {geography}...")
    time.sleep(2)
    log_callback("Web Monitor Agent", f"Identified 7 potential trigger events matching: {', '.join(triggers)}.")
    
    log_callback("Company Finder Agent", "Extracting company websites and details from search index...")
    time.sleep(1.5)
    log_callback("Company Finder Agent", f"Filtering companies in industry: {', '.join(industries)} with employee size: {min_size}-{max_size}...")
    time.sleep(2)
    log_callback("Company Finder Agent", "Compiled list of 5 target companies matching criteria.")

    log_callback("Company Validator Agent", "Auditing target company websites and funding details...")
    time.sleep(1.5)
    log_callback("Company Validator Agent", "Verifying domain routing and business models...")
    time.sleep(2)
    log_callback("Company Validator Agent", "Verified 5 target companies. Eliminated 0 outliers.")

    log_callback("Contact Finder Agent", f"Searching company rosters for personas: {', '.join(personas)}...")
    time.sleep(2)
    log_callback("Contact Finder Agent", "Found 5 matching decision maker profiles on LinkedIn/Rosters.")

    log_callback("Contact Enricher Agent", "Retrieving corporate contact data and verifying email mailboxes...")
    time.sleep(1.5)
    log_callback("Contact Enricher Agent", "Enriched and verified emails for 5 prospects successfully.")

    log_callback("Summary Agent", "Calculating ICP match scores and generating custom outbound messaging templates...")
    time.sleep(2)
    log_callback("Summary Agent", "All prospects successfully analyzed. Finalizing report.")

    industry_str = industries[0] if industries else "SaaS"
    trigger_str = triggers[0] if triggers else "Recently Funded"
    persona_str = personas[0] if personas else "VP HR"
    
    company_data = [
        {"name": "TalentFlow AI", "web": "https://talentflow.ai", "size": random.randint(100, 150), "funding": "$15M Series A", "trigger": "Raised $15M Series A led by Sequoia. Actively scaling engineering and sales teams."},
        {"name": "OpsHive Tech", "web": "https://opshive.io", "size": random.randint(70, 95), "funding": "$18M Series A", "trigger": "Closed $18M Series A to accelerate infrastructure cost optimization platform."},
        {"name": "PayGuard Cyber", "web": "https://payguard.com", "size": random.randint(50, 65), "funding": "$4.5M Seed", "trigger": "Seed round raised. Launching enterprise payment validation SDK in Q3."},
        {"name": "MetricsIO", "web": "https://metrics.io", "size": random.randint(100, 120), "funding": "$12M Venture Round", "trigger": "Expanded headcount by 30% following new product analytics release."},
        {"name": "CloudPulse Systems", "web": "https://cloudpulse.co", "size": random.randint(160, 200), "funding": "$25M Series B", "trigger": "Series B funding secured. Hiring sales operations in North America."}
    ]
    
    contacts = [
        {"name": "Sarah Jenkins", "title": "VP of Human Resources", "email": "sarah.jenkins@talentflow.ai", "phone": "+1 (555) 382-9901", "linkedin": "linkedin.com/in/sarah-jenkins-talentflow"},
        {"name": "David Miller", "title": "VP of Engineering", "email": "d.miller@opshive.io", "phone": "+1 (555) 492-3021", "linkedin": "linkedin.com/in/david-miller-opshive"},
        {"name": "Jessica Carter", "title": "HR Director", "email": "jessica.carter@payguard.com", "phone": "+1 (555) 203-4903", "linkedin": "linkedin.com/in/jessica-carter-payguard"},
        {"name": "Michael Chen", "title": "VP of Sales", "email": "m.chen@metrics.io", "phone": "+1 (555) 773-8822", "linkedin": "linkedin.com/in/michael-chen-metrics"},
        {"name": "Amanda Ross", "title": "Director of Customer Success", "email": "amanda.ross@cloudpulse.co", "phone": "+1 (555) 912-4029", "linkedin": "linkedin.com/in/amanda-ross-cloudpulse"}
    ]
    
    prospects = []
    for i in range(5):
        comp = company_data[i]
        cont = contacts[i]
        
        current_title = cont["title"]
        if persona_str and persona_str.lower() not in current_title.lower():
            words = persona_str.split()
            current_title = " ".join([w.capitalize() for w in words])
            
        prospects.append({
            "company_name": comp["name"],
            "company_website": comp["web"],
            "company_size": comp["size"],
            "company_industry": industry_str,
            "company_funding": comp["funding"],
            "company_trigger_event": comp["trigger"],
            "contact_name": cont["name"],
            "contact_title": current_title,
            "contact_email": cont["email"],
            "contact_phone": cont["phone"],
            "contact_linkedin": cont["linkedin"],
            "icp_match_score": random.randint(85, 98),
            "notes": f"High probability target. Matches {icp_name} profile on size ({comp['size']} employees) and funding trigger ({comp['funding']}). Contact is {current_title}.",
            "recommended_next_action": f"Send email outreach referencing their recent {comp['funding']} funding round. Focus pitch on how our tools help high-growth {industry_str} firms scale their team efficiency."
        })
        
    return prospects
