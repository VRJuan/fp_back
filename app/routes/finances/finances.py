from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.middlewares.auth_middleware import get_db, get_current_user
from app.schemas.financial_movement_schemas import (
    FinancialMovementCreate,
    FinancialMovementUpdate,
    FinancialMovementOut,
    FinancialSummary,
)
from app.services.financial_movement_services.financial_movement_services import (
    create_movement_service,
    get_movements_service,
    get_movement_by_id_service,
    update_movement_service,
    delete_movement_service,
    get_financial_summary_service,
)

router = APIRouter(prefix="/finances", tags=["Finances"])


@router.get("/summary", response_model=FinancialSummary)
def get_summary(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Obtiene el resumen financiero del usuario autenticado"""
    return get_financial_summary_service(current_user.id, db)


@router.get("/movements", response_model=list[FinancialMovementOut])
def get_movements(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Obtiene todos los movimientos del usuario autenticado"""
    return get_movements_service(current_user.id, db)


@router.post("/movements", response_model=FinancialMovementOut)
def create_movement(
    payload: FinancialMovementCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Crea un nuevo movimiento financiero"""
    return create_movement_service(current_user.id, payload, db)


@router.get("/movements/{movement_id}", response_model=FinancialMovementOut)
def get_movement(
    movement_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Obtiene un movimiento específico"""
    return get_movement_by_id_service(current_user.id, movement_id, db)


@router.put("/movements/{movement_id}", response_model=FinancialMovementOut)
def update_movement(
    movement_id: int,
    payload: FinancialMovementUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Actualiza un movimiento financiero"""
    return update_movement_service(current_user.id, movement_id, payload, db)


@router.delete("/movements/{movement_id}")
def delete_movement(
    movement_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Elimina un movimiento financiero"""
    return delete_movement_service(current_user.id, movement_id, db)
