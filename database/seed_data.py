from sqlalchemy.orm import Session
from backend.core.database import SessionLocal, engine, Base
import backend.models
from backend.models.user import User, ICPConfig
from backend.models.tool_registry import ToolRegistry
from backend.models.plugin import Plugin
from backend.models.agent_config import AgentConfig, AgentToolSettings
from backend.core.auth import get_password_hash
import uuid

def seed_db():
    db = SessionLocal()
    try:
        # Create tables
        Base.metadata.create_all(bind=engine)
        
        # 1. Seed Default User
        user = db.query(User).filter(User.email == "test@test.com").first()
        if not user:
            user = User(
                email="test@test.com",
                password_hash=get_password_hash("password123"),
                full_name="Alex SDR",
                role="admin"
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            print("[SEED] Registered default user: test@test.com / password123")
            
        # 2. Seed Tool Registry
        tools = [
            ("Brave Search", "Query Brave Search API for news, funding, and triggers.", "http://localhost:5001"),
            ("Firecrawl Scraper", "Scrape landing page content and convert to markdown text layouts.", "http://localhost:5002"),
            ("Apollo Search", "Locate emails and job titles at target domains.", "http://localhost:5003"),
            ("LinkedIn Profiler", "Inspect target user LinkedIn activity streams.", "http://localhost:5004"),
            ("Excel Exporter", "Compile tabular reports to structured xlsx sheets.", ""),
            ("Slack Notifications", "Dispatch channel webhook alert triggers.", ""),
            ("DeepEval Checker", "QA evaluation verification score metrics runner.", "")
        ]
        
        for name, desc, mcp_url in tools:
            t = db.query(ToolRegistry).filter(ToolRegistry.name == name).first()
            if not t:
                t = ToolRegistry(
                    name=name,
                    description=desc,
                    mcp_server_url=mcp_url,
                    is_globally_enabled=True,
                    health_status="healthy"
                )
                db.add(t)
        db.commit()
        print("[SEED] Dynamic Tool Registry populated successfully.")
        
        # 3. Seed Marketplace Plugins
        plugins = [
            ("Salesforce Sync", "Export approved leads and companies directly into Salesforce pipelines.", "ProspectIQ", "1.2.0", "export", 152),
            ("HubSpot Pipeline", "Publish approved prospects to HubSpot contact lists.", "HubSpot Devs", "2.1.0", "export", 98),
            ("Slack Channel Alerts", "Instantly post notification triggers to Slack channels.", "Slack Inc", "1.0.5", "notification", 341),
            ("Brave News Scanner", "Execute scheduled daily scans for target B2B industries.", "Brave Corp", "3.0.0", "search", 412)
        ]
        
        for name, desc, auth, ver, cat, downloads in plugins:
            p = db.query(Plugin).filter(Plugin.name == name).first()
            if not p:
                p = Plugin(
                    name=name,
                    description=desc,
                    author=auth,
                    version=ver,
                    mcp_server_url="",
                    category=cat,
                    downloads=downloads,
                    rating=4.90,
                    is_published=False
                )
                db.add(p)
        db.commit()
        print("[SEED] Plugins Marketplace catalog loaded successfully.")
        
        # 4. Seed Default ICP Configuration Profile
        icp = db.query(ICPConfig).filter(ICPConfig.user_id == user.id).first()
        if not icp:
            icp = ICPConfig(
                user_id=user.id,
                name="SaaS Sprints Series A",
                industries="SaaS, DevOps, Cloud Observability",
                company_size_min=50,
                company_size_max=500,
                funding_stages="Series A, Series B",
                geographies="US, UK, Canada",
                trigger_types="Funding Surges, Hiring Surges",
                target_personas="VP HR, Head of Recruitment, VP of Engineering",
                tech_stack="React, Node, Python, AWS",
                icp_score_threshold=60
            )
            db.add(icp)
            db.commit()
            print("[SEED] Default Ideal Customer Profile loaded successfully.")
            
        # 5. Seed default agent configs (Agent Builder templates)
        from backend.api.routes.agents import seed_default_user_agents
        seed_default_user_agents(db, user.id)
        print("[SEED] Default active agents settings loaded successfully.")
        
    except Exception as e:
        print(f"[SEED ERROR] Seeder script failed: {str(e)}")
    finally:
        db.close()

if __name__ == "__main__":
    seed_db()
