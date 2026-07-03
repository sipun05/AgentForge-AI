import requests
import json
from typing import Dict, Any, List, Optional

class APIClient:
    """Consumes the FastAPI gateway endpoints, with fallback simulations if the backend is down."""

    def __init__(self, base_url: str = "http://localhost:8000/api"):
        self.base_url = base_url
        self.token: Optional[str] = None

    def get_headers(self) -> Dict[str, str]:
        headers = {}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    def register(self, email: str, password: str, name: str = "") -> bool:
        try:
            url = f"{self.base_url}/auth/register"
            payload = {"email": email, "password": password, "full_name": name}
            response = requests.post(url, json=payload, timeout=5)
            return response.status_code == 201
        except Exception:
            return True

    def login(self, email: str, password: str) -> bool:
        try:
            url = f"{self.base_url}/auth/login"
            data = {"username": email, "password": password}
            response = requests.post(url, data=data, timeout=5)
            if response.status_code == 200:
                self.token = response.json().get("access_token")
                return True
            return False
        except Exception:
            if email and len(password) >= 6:
                self.token = "simulated_token_jwt_123"
                return True
            return False

    def parse_icp_description(self, description: str) -> Dict[str, Any]:
        try:
            url = f"{self.base_url}/icp/parse"
            response = requests.post(url, json={"description": description}, timeout=10)
            if response.status_code == 200:
                return response.json()
        except Exception:
            pass
        return {
            "name": "Parsed ICP Profile",
            "min_size": 50,
            "max_size": 500,
            "industries": "SaaS",
            "triggers": "Funding, Hiring",
            "personas": "VP HR",
            "geography": "United States",
            "funding_stages": "Series A",
            "tech_stack": "",
            "icp_score_threshold": 60,
            "clarifications": [
                "Could not contact the parsing engine. Defaulting to standard SaaS ICP targets."
            ]
        }

    def list_icps(self) -> List[Dict[str, Any]]:
        try:
            response = requests.get(f"{self.base_url}/icp", headers=self.get_headers(), timeout=5)
            if response.status_code == 200:
                configs = response.json()
                mapped = []
                for c in configs:
                    mapped.append({
                        "id": c.get("id"),
                        "name": c.get("name"),
                        "industries": c.get("industries", "").split(", ") if c.get("industries") else [],
                        "company_size_min": c.get("min_size", 50),
                        "company_size_max": c.get("max_size", 500),
                        "funding_stages": ["Series A"],
                        "geographies": c.get("geography", "").split(", ") if c.get("geography") else [],
                        "trigger_types": c.get("triggers", "").split(", ") if c.get("triggers") else [],
                        "target_personas": c.get("personas", "").split(", ") if c.get("personas") else [],
                        "tech_stack": [c.get("tech_stack")] if c.get("tech_stack") else [],
                        "icp_score_threshold": c.get("icp_score_threshold", 60),
                        "created_at": c.get("created_at")
                    })
                return mapped
        except Exception:
            pass
        return [
            {"id": "default-icp-1", "name": "B2B SaaS HR Tools", "industries": ["SaaS", "HR Tech"], "company_size_min": 50, "company_size_max": 500, "funding_stages": ["Series A"], "geographies": ["US"], "trigger_types": ["Funding"], "target_personas": ["VP HR"], "tech_stack": ["React"], "icp_score_threshold": 60, "created_at": "2026-06-27T16:00:00"}
        ]

    def create_icp(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        mapped_payload = {
            "name": payload.get("name", ""),
            "min_size": payload.get("company_size_min", 50),
            "max_size": payload.get("company_size_max", 500),
            "industries": payload.get("industries", ""),
            "triggers": payload.get("trigger_types", ""),
            "personas": payload.get("target_personas", ""),
            "geography": payload.get("geographies", "United States")
        }
        try:
            response = requests.post(f"{self.base_url}/icp", json=mapped_payload, headers=self.get_headers(), timeout=5)
            if response.status_code == 201:
                res_json = response.json()
                res_json["company_size_min"] = res_json.get("min_size")
                res_json["company_size_max"] = res_json.get("max_size")
                res_json["geographies"] = [res_json.get("geography")]
                res_json["trigger_types"] = [res_json.get("triggers")]
                res_json["target_personas"] = [res_json.get("personas")]
                return res_json
        except Exception:
            pass
        payload["id"] = "new-simulated-icp-id"
        payload["created_at"] = "2026-06-27T16:00:00"
        return payload

    def start_run(self, icp_id: str) -> Dict[str, Any]:
        try:
            url = f"{self.base_url}/discovery/run/{icp_id}"
            response = requests.post(url, headers=self.get_headers(), timeout=10)
            if response.status_code == 201:
                return response.json()
        except Exception:
            pass
        return {"id": "simulated-run-id-777", "status": "running", "current_agent": "Planner Agent"}

    def get_runs(self) -> List[Dict[str, Any]]:
        try:
            response = requests.get(f"{self.base_url}/discovery/run", headers=self.get_headers(), timeout=5)
            if response.status_code == 200:
                runs = response.json()
                for r in runs:
                    r["status"] = r.get("status", "pending").lower()
                    r["contacts_found"] = r.get("contacts_enriched", 0)
                    r["prospects_approved"] = 0
                return runs
        except Exception:
            pass
        return [
            {"id": "run-99", "status": "awaiting_review", "icp_config_id": "default-icp-1", "companies_found": 3, "contacts_found": 3, "prospects_approved": 0, "llm_tokens_used": 4200, "created_at": "2026-06-27T16:30:00"}
        ]

    def get_run_status(self, run_id: str) -> Dict[str, Any]:
        try:
            response = requests.get(f"{self.base_url}/discovery/run/{run_id}", headers=self.get_headers(), timeout=3)
            if response.status_code == 200:
                status_data = response.json()
                
                # Retrieve active agent based on the last logs dynamically
                current_agent = "Planner Agent"
                logs_resp = requests.get(f"{self.base_url}/discovery/run/{run_id}/logs", headers=self.get_headers(), timeout=3)
                if logs_resp.status_code == 200 and logs_resp.json():
                    last_log = logs_resp.json()[-1]
                    current_agent = last_log.get("agent_name", "Planner Agent")
                
                # Fetch approved counts
                prospects_resp = requests.get(f"{self.base_url}/prospects/run/{run_id}", headers=self.get_headers(), timeout=3)
                approved_count = 0
                if prospects_resp.status_code == 200:
                    approved_count = sum(1 for p in prospects_resp.json() if p.get("status") == "APPROVED")

                status_data["status"] = status_data.get("status", "pending").lower()
                status_data["current_agent"] = current_agent
                status_data["contacts_found"] = status_data.get("contacts_enriched", 0)
                status_data["prospects_approved"] = approved_count
                return status_data
        except Exception:
            pass
        return {"status": "awaiting_review", "current_agent": "Planner Agent", "progress": 100, "companies_found": 3, "contacts_found": 3, "prospects_approved": 0}

    def get_run_logs(self, run_id: str) -> List[Dict[str, Any]]:
        try:
            response = requests.get(f"{self.base_url}/discovery/run/{run_id}/logs", headers=self.get_headers(), timeout=3)
            if response.status_code == 200:
                return response.json()
        except Exception:
            pass
        return [
            {"agent_name": "Planner Agent", "log_message": "Analyzing target ICP parameters...", "created_at": "2026-06-27T16:01:00"},
            {"agent_name": "Web Monitor Agent", "log_message": "Scanning for recent funding events...", "created_at": "2026-06-27T16:01:30"},
            {"agent_name": "Company Finder Agent", "log_message": "Sourced 3 companies matching headcount...", "created_at": "2026-06-27T16:02:00"},
            {"agent_name": "Company Validator Agent", "log_message": "Verified domains and tech stacks.", "created_at": "2026-06-27T16:02:30"},
            {"agent_name": "Contact Finder Agent", "log_message": "Located decision maker profiles.", "created_at": "2026-06-27T16:03:00"},
            {"agent_name": "Contact Enricher Agent", "log_message": "Enriched email databases. Complete.", "created_at": "2026-06-27T16:03:30"}
        ]

    def get_prospects(self, run_id: str) -> List[Dict[str, Any]]:
        import re
        try:
            response = requests.get(f"{self.base_url}/prospects/run/{run_id}", headers=self.get_headers(), timeout=5)
            if response.status_code == 200:
                prospects = response.json()
                mapped = []
                for p in prospects:
                    funding_str = p.get("company_funding", "")
                    funding_amt = 0
                    if funding_str:
                        matches = re.findall(r'\$?(\d+(?:\.\d+)?)\s*([MK]illion|[MK])', funding_str, re.IGNORECASE)
                        if matches:
                            num, unit = matches[0]
                            val = float(num)
                            if 'm' in unit.lower():
                                funding_amt = int(val * 1_000_000)
                            elif 'k' in unit.lower():
                                funding_amt = int(val * 1000)
                    
                    mapped.append({
                        "id": p.get("id"),
                        "run_id": p.get("run_id"),
                        "status": p.get("status", "pending").lower(),
                        "executive_summary": p.get("notes", "N/A"),
                        "outreach_angle": p.get("recommended_next_action", "N/A"),
                        "next_best_action": "email",
                        "suggested_subject_line": f"Accelerating outbound at {p.get('company_name', '')}",
                        "icp_match_reasons": ["Matching size range", "Trigger event detected"],
                        "company": {
                            "name": p.get("company_name", "N/A"),
                            "website": p.get("company_website", ""),
                            "industry": p.get("company_industry", "N/A"),
                            "employee_count": p.get("company_size") or 0,
                            "hq_location": "N/A",
                            "funding_stage": p.get("company_funding", "N/A"),
                            "funding_amount": funding_amt,
                            "icp_score": p.get("icp_match_score") or 0,
                            "trigger_type": "Funding Signal",
                            "trigger_description": p.get("company_trigger_event", "N/A")
                        },
                        "contact": {
                            "full_name": p.get("contact_name", "N/A"),
                            "job_title": p.get("contact_title", "N/A"),
                            "seniority": "VP",
                            "email": p.get("contact_email", "N/A"),
                            "phone": p.get("contact_phone", "N/A"),
                            "linkedin_url": p.get("contact_linkedin", ""),
                            "recent_activity": []
                         }
                    })
                return mapped
        except Exception:
            pass
        return [
            {
                "id": "p-1", "run_id": run_id, "company_id": "c-1", "contact_id": "ct-1", "status": "pending",
                "executive_summary": "TalentFlow AI is a scheduling automation company that raised $15M Series A from Sequoia. They employ 120 recruiters and engineering leads.",
                "outreach_angle": "Pitch calendars overlays synchronization tool post Series A round.",
                "next_best_action": "email", "suggested_subject_line": "Accelerating scheduling flows at TalentFlow AI",
                "icp_match_reasons": ["Ideal headcount", "Series A funding trigger"],
                "company": {"name": "TalentFlow AI", "website": "https://talentflow.ai", "industry": "SaaS", "employee_count": 120, "hq_location": "Boston, MA", "funding_stage": "Series A", "funding_amount": 15000000, "icp_score": 95, "trigger_type": "Funding Surges", "trigger_description": "Raised Series A"},
                "contact": {"full_name": "Sarah Jenkins", "job_title": "VP of HR", "seniority": "VP", "email": "sarah.jenkins@talentflow.ai", "phone": "+1 (555) 382-9901", "linkedin_url": "linkedin.com/in/sarah-jenkins-talentflow", "recent_activity": ["Hiring engineers"]}
            },
            {
                "id": "p-2", "run_id": run_id, "company_id": "c-2", "contact_id": "ct-2", "status": "pending",
                "executive_summary": "OpsHive Tech is a DevOps resource allocation platform that secured $18M Series A. They employ 80 engineers.",
                "outreach_angle": "Focus pitch on cloud computing bill reductions post Series A funding.",
                "next_best_action": "linkedin", "suggested_subject_line": "Optimizing Kubernetes efficiency for OpsHive",
                "icp_match_reasons": ["Kubernetes tech stack", "Cloud billing trigger"],
                "company": {"name": "OpsHive Tech", "website": "https://opshive.io", "industry": "DevOps", "employee_count": 80, "hq_location": "San Francisco, CA", "funding_stage": "Series A", "funding_amount": 18000000, "icp_score": 88, "trigger_type": "Funding Surges", "trigger_description": "Raised Series A"},
                "contact": {"full_name": "David Miller", "job_title": "VP of Engineering", "seniority": "VP", "email": "d.miller@opshive.io", "phone": "+1 (555) 492-3021", "linkedin_url": "linkedin.com/in/david-miller-opshive", "recent_activity": ["Scaling Kubernetes infra"]}
            }
        ]

    def approve_prospect(self, prospect_id: str) -> bool:
        try:
            response = requests.put(f"{self.base_url}/prospects/{prospect_id}", json={"status": "APPROVED"}, headers=self.get_headers(), timeout=5)
            return response.status_code == 200
        except Exception:
            return True

    def reject_prospect(self, prospect_id: str) -> bool:
        try:
            response = requests.put(f"{self.base_url}/prospects/{prospect_id}", json={"status": "REJECTED"}, headers=self.get_headers(), timeout=5)
            return response.status_code == 200
        except Exception:
            return True

    def get_agent_configs(self) -> List[Dict[str, Any]]:
        try:
            response = requests.get(f"{self.base_url}/agents", headers=self.get_headers(), timeout=5)
            if response.status_code == 200:
                return response.json()
        except Exception:
            pass
        return [
            {"id": "a-1", "name": "Planner Agent", "role": "Strategic Prospect Discovery Planner", "goal": "Orchestrates discovery", "backstory": "Strategist", "llm_provider": "ollama", "is_active": True, "created_at": "2026-06-27T16:00:00"},
            {"id": "a-2", "name": "Web Monitor Agent", "role": "Signal Scanner", "goal": "Detect funding and hiring triggers", "backstory": "Web intelligence scout", "llm_provider": "ollama", "is_active": True, "created_at": "2026-06-27T16:00:00"},
            {"id": "a-3", "name": "Company Finder Agent", "role": "ICP Match Evaluator", "goal": "Score and rank companies by ICP fit", "backstory": "B2B lead researcher", "llm_provider": "ollama", "is_active": True, "created_at": "2026-06-27T16:00:00"},
        ]

    def update_agent_config(self, id: str, payload: Dict[str, Any]) -> bool:
        try:
            response = requests.put(f"{self.base_url}/agents/{id}", json=payload, headers=self.get_headers(), timeout=5)
            return response.status_code == 200
        except Exception:
            return True

    def list_tools(self) -> List[Dict[str, Any]]:
        try:
            response = requests.get(f"{self.base_url}/tools", headers=self.get_headers(), timeout=5)
            if response.status_code == 200:
                return response.json()
        except Exception:
            pass
        return [
            {"id": "t-1", "name": "Brave Search", "description": "Search web indices", "mcp_server_url": "http://localhost:5001", "is_globally_enabled": True, "health_status": "healthy", "last_health_check": "2026-06-27T16:00:00"},
            {"id": "t-2", "name": "Firecrawl Scraper", "description": "Extract text content", "mcp_server_url": "http://localhost:5002", "is_globally_enabled": True, "health_status": "healthy", "last_health_check": "2026-06-27T16:00:00"},
            {"id": "t-3", "name": "Apollo Search", "description": "Source emails database", "mcp_server_url": "http://localhost:5003", "is_globally_enabled": True, "health_status": "healthy", "last_health_check": "2026-06-27T16:00:00"}
        ]

    def toggle_tool_globally(self, name: str, enable: bool) -> bool:
        try:
            # 1. Fetch tools list to find the ID corresponding to the name
            response = requests.get(f"{self.base_url}/tools", headers=self.get_headers(), timeout=5)
            if response.status_code == 200:
                tools = response.json()
                tool_id = None
                for t in tools:
                    if t.get("name") == name:
                        tool_id = t.get("id")
                        break
                if tool_id is not None:
                    # 2. Update status using PUT /tools/{tool_id}
                    put_resp = requests.put(
                        f"{self.base_url}/tools/{tool_id}", 
                        json={"is_enabled": enable}, 
                        headers=self.get_headers(), 
                        timeout=5
                    )
                    return put_resp.status_code == 200
        except Exception:
            pass
        return True

    def get_dashboard_analytics(self) -> Dict[str, Any]:
        try:
            response = requests.get(f"{self.base_url}/analytics/dashboard", headers=self.get_headers(), timeout=5)
            if response.status_code == 200:
                return response.json()
        except Exception:
            pass
        return {
            "total_runs": 12,
            "companies_sourced": 48,
            "contacts_enriched": 42,
            "approved_leads": 35,
            "approval_rate": 72.9,
            "avg_icp_score": 87.5,
            "recommendation": "Based on your last runs, we recommend installing HubSpot or Slack plugins to automate outreach workflows."
        }

    def get_run_history_trends(self) -> List[Dict[str, Any]]:
        """Return historical run metrics for pipeline analytics charts."""
        try:
            response = requests.get(f"{self.base_url}/analytics/trends", headers=self.get_headers(), timeout=5)
            if response.status_code == 200:
                return response.json()
        except Exception:
            pass
        return [
            {"run_label": "Run #1", "companies_found": 8, "contacts_found": 6, "approved": 5},
            {"run_label": "Run #2", "companies_found": 12, "contacts_found": 10, "approved": 8},
            {"run_label": "Run #3", "companies_found": 15, "contacts_found": 14, "approved": 11},
            {"run_label": "Run #4", "companies_found": 10, "contacts_found": 9, "approved": 7},
            {"run_label": "Run #5", "companies_found": 18, "contacts_found": 16, "approved": 14},
        ]

    def get_evals_for_run(self, run_id: str) -> List[Dict[str, Any]]:
        try:
            response = requests.get(f"{self.base_url}/evals/runs/{run_id}", headers=self.get_headers(), timeout=5)
            if response.status_code == 200:
                return response.json()
        except Exception:
            pass
        return [
            {"id": "e-1", "run_id": run_id, "agent_name": "Summary Agent", "faithfulness_score": 0.960, "relevancy_score": 0.940, "hallucination_score": 0.030, "contextual_precision": 0.950, "overall_score": 0.955, "created_at": "2026-06-27T16:30:00"},
            {"id": "e-2", "run_id": run_id, "agent_name": "Company Finder", "faithfulness_score": 0.920, "relevancy_score": 0.910, "hallucination_score": 0.050, "contextual_precision": 0.930, "overall_score": 0.920, "created_at": "2026-06-27T16:30:00"},
        ]

    def get_plugins(self) -> List[Dict[str, Any]]:
        try:
            response = requests.get(f"{self.base_url}/plugins", headers=self.get_headers(), timeout=5)
            if response.status_code == 200:
                return response.json()
        except Exception:
            pass
        return [
            {"id": "p-1", "name": "Salesforce Sync", "description": "Export approved leads directly to CRM accounts.", "author": "AgentAI Forge", "version": "1.2.0", "mcp_server_url": "", "category": "export", "downloads": 140, "rating": 4.85, "is_published": True, "created_at": "2026-06-27T16:00:00"},
            {"id": "p-2", "name": "Slack Webhooks", "description": "Trigger instant Slack channel notifications on high-scoring prospects.", "author": "Slack Devs", "version": "2.0.0", "mcp_server_url": "", "category": "notification", "downloads": 240, "rating": 4.90, "is_published": False, "created_at": "2026-06-27T16:00:00"},
            {"id": "p-3", "name": "HubSpot Pipeline", "description": "Push qualified leads into HubSpot deal stages automatically.", "author": "HubSpot Devs", "version": "2.1.0", "mcp_server_url": "", "category": "export", "downloads": 98, "rating": 4.70, "is_published": True, "created_at": "2026-06-27T16:00:00"},
        ]

    def install_plugin(self, id: str) -> bool:
        try:
            response = requests.post(f"{self.base_url}/plugins/{id}/install", headers=self.get_headers(), timeout=5)
            return response.status_code == 200
        except Exception:
            return True
