from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
import io
from backend.core.database import get_db
from backend.models.user import User
from backend.models.run import Run
from backend.models.prospect import Prospect
from backend.core.auth import get_current_user
from backend.services.excel_exporter import generate_excel_workbook
from backend.services.pdf_exporter import generate_pdf_report

router = APIRouter(prefix="/exports", tags=["exports"])

@router.get("/{run_id}/excel")
def download_run_excel(
    run_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Verify run
    run = db.query(Run).filter(
        Run.id == run_id,
        Run.user_id == current_user.id
    ).first()
    
    if not run:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Discovery run not found."
        )
        
    prospects = db.query(Prospect).filter(
        Prospect.run_id == run_id,
        Prospect.status == "approved"
    ).all()
    
    if not prospects:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No approved prospects to export. Please approve prospects first."
        )
        
    # Generate openpyxl stream
    excel_data = generate_excel_workbook(prospects)
    
    return StreamingResponse(
        io.BytesIO(excel_data),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename=prospectiq_run_{run_id}.xlsx"}
    )

@router.get("/{run_id}/pdf")
def download_run_pdf(
    run_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    run = db.query(Run).filter(
        Run.id == run_id,
        Run.user_id == current_user.id
    ).first()
    
    if not run:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Discovery run not found."
        )
        
    prospects = db.query(Prospect).filter(
        Prospect.run_id == run_id,
        Prospect.status == "approved"
    ).all()
    
    if not prospects:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No approved prospects to export. Please approve prospects first."
        )
        
    # Generate PDF report data stream
    pdf_data = generate_pdf_report(run, prospects)
    
    return StreamingResponse(
        io.BytesIO(pdf_data),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=prospectiq_report_{run_id}.pdf"}
    )
