from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from app.models.financial_movement.financial_movement_model import FinancialMovement
from app.schemas.report_schemas import (
    ReportSummary,
    CategorySummary,
    RecentMovement,
    MonthlySummary,
)
from decimal import Decimal
from fastapi import HTTPException


def get_report_summary_service(user_id: int, db: Session) -> ReportSummary:
    """Genera el resumen completo de reportes para el usuario autenticado"""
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

        # Balance
        balance = total_income - total_expense

        # Conteo de ingresos
        income_count = (
            db.query(func.count(FinancialMovement.id))
            .filter(
                FinancialMovement.user_id == user_id,
                FinancialMovement.type == "ingreso",
            )
            .scalar()
        ) or 0

        # Conteo de gastos
        expense_count = (
            db.query(func.count(FinancialMovement.id))
            .filter(
                FinancialMovement.user_id == user_id,
                FinancialMovement.type == "gasto",
            )
            .scalar()
        ) or 0

        # Gastos por categoría
        expenses_by_category_query = (
            db.query(
                FinancialMovement.category,
                func.sum(FinancialMovement.amount).label("total"),
            )
            .filter(
                FinancialMovement.user_id == user_id,
                FinancialMovement.type == "gasto",
            )
            .group_by(FinancialMovement.category)
            .order_by(func.sum(FinancialMovement.amount).desc())
            .all()
        )

        expenses_by_category = [
            CategorySummary(category=cat, total=total)
            for cat, total in expenses_by_category_query
        ]

        # Ingresos por categoría
        income_by_category_query = (
            db.query(
                FinancialMovement.category,
                func.sum(FinancialMovement.amount).label("total"),
            )
            .filter(
                FinancialMovement.user_id == user_id,
                FinancialMovement.type == "ingreso",
            )
            .group_by(FinancialMovement.category)
            .order_by(func.sum(FinancialMovement.amount).desc())
            .all()
        )

        income_by_category = [
            CategorySummary(category=cat, total=total)
            for cat, total in income_by_category_query
        ]

        # Resumen mensual
        monthly_query = (
            db.query(
                extract("year", FinancialMovement.movement_date).label("year"),
                extract("month", FinancialMovement.movement_date).label("month"),
                FinancialMovement.type,
                func.sum(FinancialMovement.amount).label("total"),
            )
            .filter(FinancialMovement.user_id == user_id)
            .group_by(
                extract("year", FinancialMovement.movement_date),
                extract("month", FinancialMovement.movement_date),
                FinancialMovement.type,
            )
            .order_by(
                extract("year", FinancialMovement.movement_date).desc(),
                extract("month", FinancialMovement.movement_date).desc(),
            )
            .all()
        )

        # Procesar resumen mensual
        monthly_dict = {}
        for year, month, type_, total in monthly_query:
            month_key = f"{int(year)}-{int(month):02d}"
            if month_key not in monthly_dict:
                monthly_dict[month_key] = {"income": Decimal(0), "expense": Decimal(0)}

            if type_ == "ingreso":
                monthly_dict[month_key]["income"] += total
            else:
                monthly_dict[month_key]["expense"] += total

        monthly_summary = [
            MonthlySummary(
                month=month,
                income=data["income"],
                expense=data["expense"],
                balance=data["income"] - data["expense"],
            )
            for month, data in sorted(monthly_dict.items(), reverse=True)
        ]

        # Movimientos recientes (últimos 10)
        recent_movements_query = (
            db.query(FinancialMovement)
            .filter(FinancialMovement.user_id == user_id)
            .order_by(FinancialMovement.movement_date.desc())
            .limit(10)
            .all()
        )

        recent_movements = [
            RecentMovement(
                id=mov.id,
                type=mov.type,
                category=mov.category,
                description=mov.description,
                amount=mov.amount,
                date=mov.movement_date,
            )
            for mov in recent_movements_query
        ]

        return ReportSummary(
            total_income=total_income,
            total_expense=total_expense,
            balance=balance,
            income_count=income_count,
            expense_count=expense_count,
            expenses_by_category=expenses_by_category,
            income_by_category=income_by_category,
            monthly_summary=monthly_summary,
            recent_movements=recent_movements,
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error al generar reporte: {str(e)}")
