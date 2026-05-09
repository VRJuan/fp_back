from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.middlewares.auth_middleware import require_permission

from app.schemas.role_permission_schemas import (
    AssignRoleToUser,
    RoleCreate,        
    AssignPermissions,
    RoleDelete,      
    RemovePermissions,
    RoleResponse,
)
from app.services.role_and_permission_services.role_service import (
    activate_role_by_id,
    create_role,    
    assign_permissions_to_role,   
    assign_role_to_user,
    get_all_permissions,
    get_all_roles_service,
    soft_delete_role_by_id,
    get_role_with_permissions,
    remove_permissions_from_role
)

# --------------------------------------------------------
# Configuración del router
# --------------------------------------------------------
router = APIRouter(prefix="/roles", tags=["Roles y Permisos"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/new-rol/",summary="Crear un nuevo rol",
        dependencies=[Depends(require_permission("role-create"))])
def new_role(role: RoleCreate, db: Session = Depends(get_db)):
    created_role = create_role(db, role.name, role.description, role.active)

    return {
        "id": created_role.id,
        "name": created_role.name,
        "description": created_role.description
    }
# Asignar Permisos a un Rol
@router.post("/assign-permissions/", summary="Asignar permisos a un rol por ID",
        dependencies=[Depends(require_permission("role-assign-permission"))])
def assign_permissions(assignment: AssignPermissions, db: Session = Depends(get_db)):
    result = assign_permissions_to_role(
        db=db, 
        role_id=assignment.role_id, 
        permission_ids=assignment.permission_ids
    )
    return result


 # asignar rol a un usuario          
@router.post("/assign-role-to-user/",summary="Asignar un rol a un usuario por ID",
        dependencies=[Depends(require_permission("role-assign-to-user"))])
def assign_role_to_user_endpoint(
    assignment: AssignRoleToUser,
    db: Session = Depends(get_db)
):
    try:
        result = assign_role_to_user(db, assignment.user_id, assignment.role_id)
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    
    
#remover permisos de un rol
@router.post("/remove-permissions/", summary="Eliminar permisos de un rol por ID",dependencies=[Depends(require_permission("role-remove-permission"))])
def remove_permissions(payload: RemovePermissions, db: Session = Depends(get_db)):
    result = remove_permissions_from_role(db, payload.role_id, payload.permission_ids)
    return result

@router.get("/permissions", summary="Listar todos los permisos disponibles",
            dependencies=[Depends(require_permission("role-view"))])
def list_all_permissions(db: Session = Depends(get_db)):
    return get_all_permissions(db)

@router.get(
    "/roles",
    response_model=List[RoleResponse],
    dependencies=[Depends(require_permission("role-view"))]
)
def get_all_roles(db: Session = Depends(get_db)):
    try:
        roles = get_all_roles_service(db)
        return roles
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener roles: {str(e)}")
    
# Obtener Rol y sus Permisos
@router.get("/{role_id}", summary="Obtener un rol y sus permisos por ID",dependencies=[Depends(require_permission("role-view"))])
def get_role(role_id: int, db: Session = Depends(get_db)):  
    try:
        role_dict = get_role_with_permissions(db, role_id)
        return role_dict
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    

# Desactivar un Rol por ID        
@router.delete("/delete-rol-by-id/", summary="Desactivar un rol por su ID",dependencies=[Depends(require_permission("role-deactivate"))])
def disable_role(payload: RoleDelete, db: Session = Depends(get_db)):
    """
    Desactiva un rol por ID. Retorna error 404 si no existe y 400 si ya está inactivo.
    """
    result = soft_delete_role_by_id(db, payload.role_id)
    return {"detail": result}

@router.post("/activate-rol-by-id/", summary="Activar un rol por su ID",
             dependencies=[Depends(require_permission("role-activate"))])
def activate_role(payload: RoleDelete, db: Session = Depends(get_db)):
    """
    Activa un rol por ID. Retorna error 404 si no existe y 400 si ya está activo.
    """
    result = activate_role_by_id(db, payload.role_id)
    return {"detail": result}



# Crear Permiso

# Se elimina la creación de permisos desde este endpoint, ya que se van a manejar fijos por cada endpoint.
# ⚠️ AVISO: El sistema trabaja con permisos predefinidos.
# No está permitido crear permisos dinámicamente desde la API.
# Esta funcionalidad ha sido deshabilitada y está documentada como NO SOPORTADA.
# @router.post("/new-permissions/", summary="Crear un nuevo permiso",
#         dependencies=[Depends(require_permission("permission-create"))])
# def new_permission(permission: PermissionCreate, db: Session = Depends(get_db)):
#     created_perm = create_permission(db, permission.name, permission.description)

#     return {
#         "id": created_perm.id,
#         "name": created_perm.name,
#         "description": created_perm.description
#     }