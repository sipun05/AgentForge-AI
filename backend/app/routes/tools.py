from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from backend.app.database import get_db
from backend.app.models import User, Tool
from backend.app.schemas import ToolOut, ToolUpdate
from backend.app.auth import get_current_user

router = APIRouter(prefix="/tools", tags=["tools"])

@router.get("/", response_model=List[ToolOut])
def get_tools(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return db.query(Tool).all()

@router.put("/{tool_id}", response_model=ToolOut)
def update_tool_status(
    tool_id: int,
    tool_in: ToolUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    tool = db.query(Tool).filter(Tool.id == tool_id).first()
    if not tool:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tool not found"
        )
        
    update_data = tool_in.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(tool, field, value)
        
    db.commit()
    db.refresh(tool)
    return tool
