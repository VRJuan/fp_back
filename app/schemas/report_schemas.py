from pydantic import BaseModel
from typing import List, Optional
from decimal import Decimal
from datetime import date


class CategorySummary(BaseModel):
    """Resumen de gastos/ingresos por categoría"""
    category: str
    total: Decimal


class RecentMovement(BaseModel):
    """Movimiento reciente para el resumen"""
    id: int
    type: str  # ingreso o gasto
    category: str
    description: str
    amount: Decimal
    date: date


class MonthlySummary(BaseModel):
    """Resumen mensual de ingresos y gastos"""
    month: str  # Formato: YYYY-MM
    income: Decimal
    expense: Decimal
    balance: Decimal


class ReportSummary(BaseModel):
    """Respuesta completa del resumen de reportes"""
    total_income: Decimal
    total_expense: Decimal
    balance: Decimal
    income_count: int
    expense_count: int
    expenses_by_category: List[CategorySummary]
    income_by_category: List[CategorySummary]
    monthly_summary: List[MonthlySummary]
    recent_movements: List[RecentMovement]
