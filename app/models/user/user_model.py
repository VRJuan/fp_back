import uuid
from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime, timezone, timedelta
from app.core.database import Base


class User(Base):
    __tablename__ = "api_users"  
    
    id = Column(Integer, primary_key=True, index=True)
    uuid = Column(String(36), default=lambda: str(uuid.uuid4()), unique=True, index=True)  # Unique identifier
    principal_name = Column(String(255), unique=True, index=True)
    surname = Column(String(255))
    display_name = Column(String(255))    
    email = Column(String(255), unique=True, index=True)
    password_hash = Column(String(512), nullable=True)
    job_title = Column(String(255))  # Job title   
    role = Column(Integer, nullable=False, default=5)  # Ahora es un entero, sin ForeignKey
    joining_date = Column(DateTime(timezone=True))  # Renamed from "fecha_ingreso"
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc) - timedelta(hours=5))  #-5 para utc colombia
    
