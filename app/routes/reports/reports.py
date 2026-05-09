from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.middlewares.auth_middleware import get_db, get_current_user
from app.schemas.report_schemas import ReportSummary
from app.services.report_services.report_services import get_report_summary_service

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.get("/summary", response_model=ReportSummary)
def get_summary(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Obtiene el resumen completo de reportes del usuario autenticado.
    Incluye totales, categorías, resumen mensual y movimientos recientes.
    """
    return get_report_summary_service(current_user.id, db)
