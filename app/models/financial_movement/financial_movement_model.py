from sqlalchemy import Column, Integer, String, DateTime, Numeric, Date, ForeignKey
from datetime import datetime, timezone, timedelta
from app.core.database import Base


class FinancialMovement(Base):
    __tablename__ = "api_financial_movements"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("api_users.id"), nullable=False, index=True)
    type = Column(String(50), nullable=False)  # ingreso o gasto
    category = Column(String(255), nullable=False)
    description = Column(String(500), nullable=False)
    amount = Column(Numeric(15, 2), nullable=False)
    movement_date = Column(Date, nullable=False, index=True)
    note = Column(String(500), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc) - timedelta(hours=5))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc) - timedelta(hours=5), onupdate=lambda: datetime.now(timezone.utc) - timedelta(hours=5))
