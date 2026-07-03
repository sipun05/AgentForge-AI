from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app.database import Base, engine, SessionLocal
from backend.app.models import Tool, Plugin
from backend.app.routes import auth, icp, discovery, prospects, tools, agents, plugins, recs, analytics


# Initialize database schemas
Base.metadata.create_all(bind=engine)

# Database seeder function
def seed_default_platform_data():
    db = SessionLocal()
    try:
        # 1. Seed default Tools in registry
        default_tools = [
            {"name": "Brave Search", "desc": "Searches the web for business triggers, news, and company listings.", "cat": "Search"},
            {"name": "Firecrawl Scraper", "desc": "Scrapes homepage texts and verifies business size and operations.", "cat": "Scraping"},
            {"name": "Apollo Search", "desc": "Locates decision maker names, job titles, and LinkedIn profile URLs.", "cat": "Contacts"},
            {"name": "LinkedIn Profiler", "desc": "Extracts corporate profiles and checks personnel changes.", "cat": "Contacts"},
            {"name": "Excel Exporter", "desc": "Compiles multi-sheet spreadsheet worksheets for download.", "cat": "Custom"},
            {"name": "Slack Notifications", "desc": "Triggers immediate Slack alert channels for funding triggers.", "cat": "Notification"}
        ]
        
        for item in default_tools:
            existing = db.query(Tool).filter(Tool.name == item["name"]).first()
            if not existing:
                tool = Tool(
                    name=item["name"],
                    description=item["desc"],
                    category=item["cat"],
                    is_enabled=True,
                    health_status="HEALTHY"
                )
                db.add(tool)
        db.commit()

        # 2. Seed default Plugins in marketplace
        default_plugins = [
            {"name": "Slack Notifications", "desc": "Pushes real-time lead trigger notifications to your company Slack channel.", "icon": "💬", "author": "Slack Inc."},
            {"name": "Salesforce Synchronizer", "desc": "Syncs approved B2B SaaS prospects directly into Salesforce CRM lead queues.", "icon": "☁️", "author": "Salesforce"},
            {"name": "HubSpot CRM Connector", "desc": "Syncs contact details, emails, and recommended actions into HubSpot pipelines.", "icon": "🧡", "author": "HubSpot"},
            {"name": "DeepEval Quality Checker", "desc": "Performs automatic reasoning, hallucination checks, and faithfulness metrics auditing.", "icon": "🧪", "author": "Confident AI"}
        ]
        
        for item in default_plugins:
            existing = db.query(Plugin).filter(Plugin.name == item["name"]).first()
            if not existing:
                plg = Plugin(
                    name=item["name"],
                    description=item["desc"],
                    icon=item["icon"],
                    author=item["author"],
                    is_installed=False
                )
                db.add(plg)
        db.commit()

    except Exception as e:
        print(f"Error seeding default platform data: {e}")
    finally:
        db.close()

# Run database seeder
seed_default_platform_data()

app = FastAPI(
    title="B2B SaaS Prospect Intelligence Platform API v2.0",
    description="Agentic platform endpoints supporting Dynamic Tool Registry, Agent Builder, and Multi-LLM Routing.",
    version="2.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins for local hackathon demo
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api")
app.include_router(icp.router, prefix="/api")
app.include_router(discovery.router, prefix="/api")
app.include_router(prospects.router, prefix="/api")
app.include_router(tools.router, prefix="/api")
app.include_router(agents.router, prefix="/api")
app.include_router(plugins.router, prefix="/api")
app.include_router(recs.router, prefix="/api")
app.include_router(analytics.router, prefix="/api")

@app.get("/")
def read_root():
    return {
        "status": "healthy",
        "service": "B2B SaaS Prospect Intelligence Platform API v2.0",
        "documentation": "/docs"
    }
