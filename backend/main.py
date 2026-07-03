from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.core.database import engine, Base
from backend.api.middleware import LogRequestsMiddleware

# Import routes dynamically to prevent import conflicts
from backend.api.routes.auth import router as auth_router
from backend.api.routes.runs import router as runs_router
from backend.api.routes.prospects import router as prospects_router
from backend.api.routes.agents import router as agents_router
from backend.api.routes.tools import router as tools_router
from backend.api.routes.plugins import router as plugins_router
from backend.api.routes.evals import router as evals_router
from backend.api.routes.exports import router as exports_router
from backend.api.routes.icp_configs import router as icp_router
from backend.api.routes.analytics import router as analytics_router

# Create Database tables on launch
try:
    # Explicitly import all models to make sure SQLAlchemy binds them to metadata
    import backend.models.user
    import backend.models.run
    import backend.models.company
    import backend.models.contact
    import backend.models.prospect
    import backend.models.agent_config
    import backend.models.tool_registry
    import backend.models.plugin
    import backend.models.eval_result
    
    Base.metadata.create_all(bind=engine)
    print("[OK] Database tables verified & compiled successfully.")
except Exception as e:
    print(f"[WARNING] Database tables instantiation skipped/failed: {str(e)}")

app = FastAPI(
    title="AgentAI Forge API Gateway",
    description="Agentic B2B Sourcing pipeline backend microservices.",
    version="3.0.0"
)

# CORS Policy
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Custom logging Middleware
app.add_middleware(LogRequestsMiddleware)

# Bind all API Routers
app.include_router(auth_router, prefix="/api")
app.include_router(runs_router, prefix="/api")
app.include_router(prospects_router, prefix="/api")
app.include_router(agents_router, prefix="/api")
app.include_router(tools_router, prefix="/api")
app.include_router(plugins_router, prefix="/api")
app.include_router(evals_router, prefix="/api")
app.include_router(exports_router, prefix="/api")
app.include_router(icp_router, prefix="/api")
app.include_router(analytics_router, prefix="/api")

@app.get("/")
def get_root():
    return {"status": "online", "service": "AgentAI Forge API Gateway", "version": "3.0.0"}
