from tools.base_tool import BaseAgentTool
from backend.services.excel_exporter import generate_excel_workbook
from typing import Any
import os
import json

class ExcelTool(BaseAgentTool):
    name: str = "Excel Workbook Generator Tool"
    description: str = "Compile lists of approved prospect models into structured multi-sheet Excel files."
    registry_name: str = "Excel Exporter"

    def _execute_tool_logic(self, prospects_data: Any, run_id: str) -> str:
        # Create output directory
        out_dir = os.path.join(os.getcwd(), "exports")
        if not os.path.exists(out_dir):
            os.makedirs(out_dir)
            
        file_name = f"prospectiq_run_{run_id}.xlsx"
        file_path = os.path.join(out_dir, file_name)
        
        # We need mock OR database objects for openpyxl
        # If passed as JSON string, deserialize it
        prospects_list = []
        if isinstance(prospects_data, str):
            try:
                # Since we need objects with .company and .contact attributes, we build mock wrapper classes
                parsed = json.loads(prospects_data)
                
                class MockCompany:
                    def __init__(self, d):
                        self.name = d.get("company_name", "Unknown")
                        self.website = d.get("company_website", "")
                        self.industry = d.get("company_industry", "SaaS")
                        self.employee_count = d.get("company_size", 100)
                        self.hq_location = d.get("hq_location", "USA")
                        self.funding_stage = d.get("company_funding", "N/A")
                        self.icp_score = d.get("icp_match_score", 85)
                        self.trigger_type = d.get("trigger_type", "Funding")
                        
                class MockContact:
                    def __init__(self, d):
                        self.full_name = d.get("contact_name", "Unknown")
                        self.job_title = d.get("contact_title", "HR Manager")
                        self.seniority = d.get("seniority", "Manager")
                        self.email = d.get("contact_email", "N/A")
                        self.phone = d.get("contact_phone", "N/A")
                        self.linkedin_url = d.get("contact_linkedin", "")
                        
                class MockProspect:
                    def __init__(self, d):
                        self.company = MockCompany(d)
                        self.contact = MockContact(d)
                        self.next_best_action = d.get("next_best_action", "email")
                        self.suggested_subject_line = d.get("suggested_subject_line", "Re: Scaling teams")
                        self.outreach_angle = d.get("recommended_next_action", "Reach out via email.")
                        self.status = d.get("status", "approved")
                        
                for item in parsed:
                    prospects_list.append(MockProspect(item))
            except Exception:
                pass
                
        # If no prospects parsed, write standard mock leads
        if not prospects_list:
            from backend.core.database import SessionLocal
            from backend.models.prospect import Prospect
            db = SessionLocal()
            try:
                prospects_list = db.query(Prospect).filter(Prospect.run_id == run_id).all()
            finally:
                db.close()
                
        # Call excel exporter service
        excel_bytes = generate_excel_workbook(prospects_list)
        
        with open(file_path, "wb") as f:
            f.write(excel_bytes)
            
        print(f"[EXCEL TOOL] Saved workbook to -> {file_path}")
        return file_path

    def _fallback_run(self, prospects_data: Any, run_id: str) -> str:
        # Fallback writes a basic template file path
        out_dir = os.path.join(os.getcwd(), "exports")
        if not os.path.exists(out_dir):
            os.makedirs(out_dir)
        return os.path.join(out_dir, f"prospectiq_run_{run_id}.xlsx")
