import uuid
from sqlalchemy import Column, Integer, String, DateTime, Boolean
from datetime import datetime, timezone, timedelta
from app.core.database import Base


class RegistrationRequest(Base):
    __tablename__ = "api_registration_requests"

    id = Column(Integer, primary_key=True, index=True)
    uuid = Column(String(36), default=lambda: str(uuid.uuid4()), unique=True, index=True)
    email = Column(String(255), unique=True, index=True)
    verification_code = Column(String(255), index=True)
    full_name = Column(String(255))
    principal_name = Column(String(255), unique=True, index=True)
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc) - timedelta(hours=5))
    expires_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc) - timedelta(hours=5) + timedelta(hours=24))
    verified_at = Column(DateTime(timezone=True), nullable=True)
