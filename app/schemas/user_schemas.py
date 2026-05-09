from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

class UserBase(BaseModel):
    principal_name: Optional[str] = None
    surname: Optional[str] = None
    display_name: Optional[str] = None
    email: EmailStr
    job_title: Optional[str] = None
    role: Optional[int] = None
    joining_date: Optional[datetime] = None


class UserCreate(UserBase):
    """Datos necesarios para crear un usuario."""
    password: Optional[str] = None


class UserUpdate(BaseModel):
    """Datos opcionales para actualizar un usuario."""
    principal_name: Optional[str] = None
    surname: Optional[str] = None
    display_name: Optional[str] = None
    job_title: Optional[str] = None
    role: Optional[int] = None
    password: Optional[str] = None


class UserOut(UserBase):
    """
    Datos que se devuelven al frontend.
    Incluye id, uuid y created_at.
    """
    id: int
    uuid: str
    created_at: datetime
    password_configured: bool = False

    class Config:
        
        from_attributes = True
