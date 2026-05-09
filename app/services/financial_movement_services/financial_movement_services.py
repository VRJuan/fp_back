from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.financial_movement.financial_movement_model import FinancialMovement
from app.schemas.financial_movement_schemas import (
    FinancialMovementCreate,
    FinancialMovementUpdate,
    FinancialSummary,
)
from fastapi import HTTPException
from decimal import Decimal
from datetime import date


def create_movement_service(
    user_id: int, movement_data: FinancialMovementCreate, db: Session
):
    """Crea un nuevo movimiento financiero"""
    try:
        new_movement = FinancialMovement(
            user_id=user_id,
            type=movement_data.type,
            category=movement_data.category,
            description=movement_data.description,
            amount=movement_data.amount,
            movement_date=movement_data.movement_date,
            note=movement_data.note,
        )
        db.add(new_movement)
        db.commit()
        db.refresh(new_movement)
        return new_movement
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=f"Error al crear movimiento: {str(e)}")


def get_movements_service(user_id: int, db: Session):
    """Obtiene todos los movimientos del usuario ordenados por fecha descendente"""
    try:
        movements = (
            db.query(FinancialMovement)
            .filter(FinancialMovement.user_id == user_id)
            .order_by(FinancialMovement.movement_date.desc())
            .all()
        )
        return movements
    except Exception as e:
        raise HTTPException(
            status_code=400, detail=f"Error al obtener movimientos: {str(e)}"
        )


def get_movement_by_id_service(user_id: int, movement_id: int, db: Session):
    """Obtiene un movimiento específico verificando que pertenezca al usuario"""
    try:
        movement = (
            db.query(FinancialMovement)
            .filter(
                FinancialMovement.id == movement_id,
                FinancialMovement.user_id == user_id,
            )
            .first()
        )
        if not movement:
            raise HTTPException(
                status_code=404, detail="Movimiento no encontrado o no pertenece al usuario"
            )
        return movement
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=400, detail=f"Error al obtener movimiento: {str(e)}"
        )


def update_movement_service(
    user_id: int,
    movement_id: int,
    update_data: FinancialMovementUpdate,
    db: Session,
):
    """Actualiza un movimiento financiero existente"""
    try:
        movement = get_movement_by_id_service(user_id, movement_id, db)

        update_dict = update_data.model_dump(exclude_unset=True)
        for key, value in update_dict.items():
            if value is not None:
                setattr(movement, key, value)

        db.commit()
        db.refresh(movement)
        return movement
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=f"Error al actualizar movimiento: {str(e)}")


def delete_movement_service(user_id: int, movement_id: int, db: Session):
    """Elimina un movimiento financiero"""
    try:
        movement = get_movement_by_id_service(user_id, movement_id, db)
        db.delete(movement)
        db.commit()
        return {"message": "Movimiento eliminado exitosamente"}
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=f"Error al eliminar movimiento: {str(e)}")


def get_financial_summary_service(user_id: int, db: Session) -> FinancialSummary:
    """Calcula el resumen financiero del usuario"""
    try:
        # Total ingresos
        total_income = (
            db.query(func.sum(FinancialMovement.amount))
            .filter(
                FinancialMovement.user_id == user_id,
                FinancialMovement.type == "ingreso",
            )
            .scalar()
        ) or Decimal(0)

        # Total gastos
        total_expense = (
            db.query(func.sum(FinancialMovement.amount))
            .filter(
                FinancialMovement.user_id == user_id,
                FinancialMovement.type == "gasto",
            )
            .scalar()
        ) or Decimal(0)

        # Total movimientos
        total_movements = (
            db.query(func.count(FinancialMovement.id))
            .filter(FinancialMovement.user_id == user_id)
            .scalar()
        ) or 0

        # Balance
        balance = total_income - total_expense

        return FinancialSummary(
            total_income=total_income,
            total_expense=total_expense,
            balance=balance,
            total_movements=total_movements,
        )
    except Exception as e:
        raise HTTPException(
            status_code=400, detail=f"Error al calcular resumen: {str(e)}"
        )
