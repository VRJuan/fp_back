from pydantic import BaseModel, Field, field_validator
from datetime import date, datetime
from typing import Optional
from decimal import Decimal


class FinancialMovementCreate(BaseModel):
    """Esquema para crear un movimiento financiero"""
    type: str = Field(..., description="ingreso o gasto")
    category: str = Field(..., min_length=1, description="Categoría del movimiento")
    description: str = Field(..., min_length=1, max_length=500, description="Descripción")
    amount: Decimal = Field(..., gt=0, description="Monto (debe ser mayor a 0)")
    movement_date: date = Field(..., description="Fecha del movimiento")
    note: Optional[str] = Field(None, max_length=500, description="Observación opcional")

    @field_validator("type")
    @classmethod
    def validate_type(cls, v):
        if v not in ["ingreso", "gasto"]:
            raise ValueError("El tipo debe ser 'ingreso' o 'gasto'")
        return v


class FinancialMovementUpdate(BaseModel):
    """Esquema para actualizar un movimiento financiero"""
    type: Optional[str] = Field(None, description="ingreso o gasto")
    category: Optional[str] = Field(None, min_length=1)
    description: Optional[str] = Field(None, min_length=1, max_length=500)
    amount: Optional[Decimal] = Field(None, gt=0)
    movement_date: Optional[date] = None
    note: Optional[str] = Field(None, max_length=500)

    @field_validator("type")
    @classmethod
    def validate_type(cls, v):
        if v is not None and v not in ["ingreso", "gasto"]:
            raise ValueError("El tipo debe ser 'ingreso' o 'gasto'")
        return v


class FinancialMovementOut(BaseModel):
    """Esquema de respuesta para un movimiento financiero"""
    id: int
    user_id: int
    type: str
    category: str
    description: str
    amount: Decimal
    movement_date: date
    note: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class FinancialSummary(BaseModel):
    """Esquema para el resumen financiero"""
    total_income: Decimal
    total_expense: Decimal
    balance: Decimal
    total_movements: int
