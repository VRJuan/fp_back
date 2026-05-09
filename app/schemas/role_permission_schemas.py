from pydantic import BaseModel
from typing import List, Optional

class RoleCreate(BaseModel):
    name: str
    description: Optional[str] = None
    active: Optional[bool] = True
class AssignPermissions(BaseModel):
    role_id: int
    permission_ids: List[int]

class AssignRoleToUser(BaseModel):
    user_id: int
    role_id: int

class RoleDelete(BaseModel):
    role_id: int
    
class RemovePermissions(BaseModel):
    role_id: int
    permission_ids: List[int]


class RoleResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    active: bool


#Se eliminará la creación de permisos desde este endpoint, ya que se van a manejar fijos por cada endpoint.
# ⚠️ AVISO: El sistema trabaja con permisos predefinidos.
# No está permitido crear permisos dinámicamente desde la API.
# Esta funcionalidad ha sido deshabilitada y está documentada como NO SOPORTADA.
# class PermissionCreate(BaseModel):
#     name: str
#     description: Optional[str] = None