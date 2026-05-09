from sqlalchemy import Column, Integer, String, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from app.core.database import Base

# Roles
class Role(Base):
    __tablename__ = "api_roles"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(String(255), nullable=True)
    # Agregamos la nueva columna
    active = Column(Boolean, default=True)

    permissions = relationship("Permission", secondary="api_role_permissions", back_populates="roles")

# Permisos
class Permission(Base):
    __tablename__ = "api_permissions"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(String(255), nullable=True)
    # Agregamos la nueva columna estado para softdelete
    active = Column(Boolean, default=True)

    roles = relationship("Role", secondary="api_role_permissions", back_populates="permissions")

# tabla intermedia
class RolePermission(Base):
    __tablename__ = "api_role_permissions"

    role_id = Column(Integer, ForeignKey("api_roles.id"), primary_key=True)
    permission_id = Column(Integer, ForeignKey("api_permissions.id"), primary_key=True)
