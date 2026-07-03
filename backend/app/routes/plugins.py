from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from backend.app.database import get_db
from backend.app.models import User, Plugin, Tool
from backend.app.schemas import PluginOut
from backend.app.auth import get_current_user

router = APIRouter(prefix="/plugins", tags=["plugins"])

@router.get("/", response_model=List[PluginOut])
def get_plugins(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return db.query(Plugin).all()

@router.post("/{plugin_id}/install", response_model=PluginOut)
def install_plugin(
    plugin_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    plugin = db.query(Plugin).filter(Plugin.id == plugin_id).first()
    if not plugin:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Plugin not found"
        )
        
    plugin.is_installed = True
    db.commit()
    db.refresh(plugin)
    
    # Also register the plugin as an active tool in the registry automatically
    existing_tool = db.query(Tool).filter(Tool.name == plugin.name).first()
    if not existing_tool:
        # Map icon to category
        category = "Notification"
        if "Slack" in plugin.name or "Email" in plugin.name:
            category = "Notification"
        elif "HubSpot" in plugin.name or "Salesforce" in plugin.name:
            category = "Custom"
        elif "DeepEval" in plugin.name:
            category = "Custom"
            
        tool = Tool(
            name=plugin.name,
            description=plugin.description,
            category=category,
            is_enabled=True,
            health_status="HEALTHY"
        )
        db.add(tool)
        db.commit()
        
    return plugin

@router.post("/{plugin_id}/uninstall", response_model=PluginOut)
def uninstall_plugin(
    plugin_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    plugin = db.query(Plugin).filter(Plugin.id == plugin_id).first()
    if not plugin:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Plugin not found"
        )
        
    plugin.is_installed = False
    db.commit()
    db.refresh(plugin)
    
    # Disable the tool in registry
    existing_tool = db.query(Tool).filter(Tool.name == plugin.name).first()
    if existing_tool:
        existing_tool.is_enabled = False
        db.commit()
        
    return plugin
