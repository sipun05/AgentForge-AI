from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from backend.core.database import get_db
from backend.models.user import User
from backend.models.plugin import Plugin
from backend.models.tool_registry import ToolRegistry
from backend.api.schemas import PluginOut, PluginCreate
from backend.core.auth import get_current_user

router = APIRouter(prefix="/plugins", tags=["plugins"])

@router.get("/", response_model=List[PluginOut])
def get_marketplace_plugins(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return db.query(Plugin).all()

@router.post("/{id}/install", response_model=PluginOut)
def install_marketplace_plugin(
    id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    plugin = db.query(Plugin).filter(Plugin.id == id).first()
    if not plugin:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Plugin not found in marketplace."
        )
        
    plugin.is_published = True  # Used to denote installed status in our simple mapping
    plugin.downloads += 1
    db.commit()
    db.refresh(plugin)
    
    # Also register the plugin as an active tool in the registry automatically
    tool_name = plugin.name
    existing_tool = db.query(ToolRegistry).filter(ToolRegistry.name == tool_name).first()
    if not existing_tool:
        tool = ToolRegistry(
            name=tool_name,
            description=plugin.description,
            mcp_server_url=plugin.mcp_server_url,
            is_globally_enabled=True,
            health_status="healthy"
        )
        db.add(tool)
        db.commit()
    else:
        existing_tool.is_globally_enabled = True
        db.commit()
        
    return plugin

@router.post("/publish", response_model=PluginOut, status_code=status.HTTP_201_CREATED)
def publish_plugin(
    plugin_in: PluginCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Register the published plugin
    db_plugin = Plugin(
        name=plugin_in.name,
        description=plugin_in.description,
        mcp_server_url=plugin_in.mcp_server_url,
        category=plugin_in.category,
        author=current_user.full_name or current_user.email,
        version="1.0.0",
        downloads=0,
        rating=5.00,
        is_published=False,
        published_by=current_user.id
    )
    db.add(db_plugin)
    db.commit()
    db.refresh(db_plugin)
    return db_plugin
