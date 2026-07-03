from typing import List
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from backend.core.database import get_db
from backend.models.user import User
from backend.models.tool_registry import ToolRegistry
from backend.api.schemas import ToolOut, ToolUpdate
from backend.core.auth import get_current_user

router = APIRouter(prefix="/tools", tags=["tools"])

@router.get("/", response_model=List[ToolOut])
def get_registered_tools(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return db.query(ToolRegistry).all()

@router.patch("/{name}/enable", response_model=ToolOut)
def enable_tool_globally(
    name: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    tool = db.query(ToolRegistry).filter(ToolRegistry.name == name).first()
    if not tool:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Tool '{name}' not found in registry."
        )
        
    tool.is_globally_enabled = True
    db.commit()
    db.refresh(tool)
    return tool

@router.patch("/{name}/disable", response_model=ToolOut)
def disable_tool_globally(
    name: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    tool = db.query(ToolRegistry).filter(ToolRegistry.name == name).first()
    if not tool:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Tool '{name}' not found in registry."
        )
        
    tool.is_globally_enabled = False
    db.commit()
    db.refresh(tool)
    return tool

@router.get("/health")
def perform_tools_health_check(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    tools = db.query(ToolRegistry).all()
    results = []
    
    for tool in tools:
        # Simulate health pings to MCP servers (e.g. Brave, Firecrawl)
        # In a real environment, we'd make a request, but for hackathon, pings default to HEALTHY
        # unless missing API keys.
        has_key = True
        
        # Check setting key presence
        from backend.config import settings
        if tool.name == "Brave Search" and not settings.BRAVE_SEARCH_API_KEY:
            has_key = False
        elif tool.name == "Firecrawl Scraper" and not settings.FIRECRAWL_API_KEY:
            has_key = False
        elif tool.name == "Apollo Search" and not settings.APOLLO_API_KEY:
            has_key = False
            
        health = "healthy" if has_key else "degraded"
        
        tool.health_status = health
        tool.last_health_check = datetime.utcnow()
        db.commit()
        
        results.append({
            "name": tool.name,
            "mcp_server_url": tool.mcp_server_url,
            "health_status": health,
            "last_health_check": tool.last_health_check
        })
        
    return results
