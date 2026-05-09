from typing import List
from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.models.role.role_model import Role, Permission
from app.models.user.user_model import User

def create_role(db: Session, name: str, description: str, active: bool):
    """
    Crea un nuevo rol si no existe. 
    Retorna una excepción HTTP 400 si el rol ya existe.
    """
    existing_role = db.query(Role).filter(Role.name == name).first()
    if existing_role:
        raise HTTPException(
            status_code=400,
            detail={"error": "El rol ya existe", "name": name, "active": existing_role.active}
        )

    role = Role(name=name, description=description, active=active)
    db.add(role)
    db.commit()
    db.refresh(role)

    return role

def assign_permissions_to_role(db: Session, role_id: int, permission_ids: list[int]):
    """
    Asigna una lista de permisos a un rol.
    - 404 si el rol no existe.
    - Retorna permisos asignados, ya asignados y no encontrados.
    """
    role = db.query(Role).filter(Role.id == role_id).first()
    if not role:
        raise HTTPException(status_code=404, detail={"error": "Rol no encontrado", "role_id": role_id})

    existing_permissions = db.query(Permission).filter(Permission.id.in_(permission_ids)).all()
    found_permission_ids = {perm.id for perm in existing_permissions}
    not_found_permission_ids = list(set(permission_ids) - found_permission_ids)
    
    already_assigned = {perm.id for perm in role.permissions}
    new_permissions = [perm for perm in existing_permissions if perm.id not in already_assigned]

    if new_permissions:
        role.permissions.extend(new_permissions)
        db.commit()
        db.refresh(role)

    return {
        "role_id": role.id,
        "role_name": role.name,
        "assigned_permissions": [{"id": perm.id, "name": perm.name} for perm in new_permissions],
        "already_assigned_permissions": [{"id": perm.id, "name": perm.name} for perm in existing_permissions if perm.id in already_assigned],
        "not_found_permissions": not_found_permission_ids
    }

def get_role_with_permissions(db: Session, role_id: int) -> dict:
    """
    Retorna un rol con sus permisos.
    """
    role = db.query(Role).filter(Role.id == role_id).first()
    if not role:
        raise HTTPException(status_code=404, detail={"error": "Rol no encontrado", "role_id": role_id})

    return {
        "id": role.id,
        "name": role.name,
        "active": role.active,
        "permissions": [{"id": p.id, "name": p.name} for p in role.permissions]
    }

def assign_role_to_user(db: Session, user_id: int, role_id: int):
    """
    Asigna un rol a un usuario.
    - 404 si el usuario o el rol no existen.
    - 403 si el rol está inactivo.
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail={"error": "Usuario no encontrado", "user_id": user_id})

    role = db.query(Role).filter(Role.id == role_id).first()
    if not role:
        raise HTTPException(status_code=404, detail={"error": "Rol no encontrado", "role_id": role_id})

    if not role.active:
        raise HTTPException(status_code=403, detail={"error": "El rol está inactivo", "role_id": role_id})

    user.role = role.id  
    db.commit()
    db.refresh(user)

    return {
        "user": {
            "id": user.id,
            "email": user.email,
            "display_name": user.display_name
        },
        "assigned_role": {
            "id": role.id,
            "name": role.name,
            "description": role.description
        }
    }
PROTECTED_ROLE_NAME = "Rol Principal"

def soft_delete_role_by_id(db: Session, role_id: int):
    role = db.query(Role).filter(Role.id == role_id).first()

    if not role:
        raise HTTPException(status_code=404, detail={"error": "El rol no existe", "role_id": role_id})

    if role.name == PROTECTED_ROLE_NAME:
        raise HTTPException(status_code=403, detail={"error": "No se puede desactivar el rol principal"})

    if not role.active:
        raise HTTPException(status_code=400, detail={"error": "El rol ya está desactivado", "role_id": role_id})

    role.active = False
    db.commit()
    db.refresh(role)

    return {"detail": f"Rol '{role.name}' con ID {role_id} ha sido desactivado correctamente."}

def activate_role_by_id(db: Session, role_id: int):
    """
    Marca el rol como activo.
    - 404 si no existe.
    - 400 si ya está activo.
    """
    role = db.query(Role).filter(Role.id == role_id).first()

    if not role:
        raise HTTPException(status_code=404, detail={"error": "El rol no existe", "role_id": role_id})

    if role.active:
        raise HTTPException(status_code=400, detail={"error": "El rol ya está activo", "role_id": role_id})

    role.active = True
    db.commit()
    db.refresh(role)

    return f"Rol '{role.name}' con ID {role_id} ha sido activado correctamente."


def remove_permissions_from_role(db: Session, role_id: int, permission_ids: list[int]) -> dict:
    role = db.query(Role).filter(Role.id == role_id).first()
    if not role:
        raise HTTPException(status_code=404, detail={"error": "Rol no encontrado", "role_id": role_id})

    if role.name == PROTECTED_ROLE_NAME:
        raise HTTPException(status_code=403, detail={"error": "No se pueden quitar permisos del rol principal"})

    existing_permissions = db.query(Permission).filter(Permission.id.in_(permission_ids)).all()
    found_permission_ids = {perm.id for perm in existing_permissions}
    not_found_permissions = list(set(permission_ids) - found_permission_ids)

    assigned_permissions = {perm.id for perm in role.permissions}
    not_assigned_permissions = [perm.id for perm in existing_permissions if perm.id not in assigned_permissions]

    removed_permissions = []
    for perm in existing_permissions:
        if perm.id in assigned_permissions:
            role.permissions.remove(perm)
            removed_permissions.append({"id": perm.id, "name": perm.name})

    db.commit()
    db.refresh(role)

    return {
        "detail": f"Operación completada en el rol '{role.name}'",
        "role_id": role.id,
        "removed_permissions": removed_permissions,
        "not_assigned_permissions": not_assigned_permissions,
        "not_found_permissions": not_found_permissions,
        "current_permissions": [{"id": perm.id, "name": perm.name} for perm in role.permissions]
    }


def get_all_permissions(db: Session):
    """
    Retorna todos los permisos del sistema.
    """
    permissions = db.query(Permission).order_by(Permission.name).all()
    return [{"id": p.id, "name": p.name, "description": p.description, "active": p.active} for p in permissions]

def get_all_roles_service(db: Session) -> List[Role]:
    return db.query(Role).all()


#Se eliminará la creación de permisos desde este endpoint, ya que se van a manejar fijos por cada endpoint.
# ⚠️ AVISO: El sistema trabaja con permisos predefinidos.
# No está permitido crear permisos dinámicamente desde la API.
# Esta funcionalidad ha sido deshabilitada y está documentada como NO SOPORTADA.
# def create_permission(db: Session, name: str, description: str = None):
#     """
#     Crea un nuevo permiso si no existe.
#     Retorna una excepción HTTP 400 si el permiso ya existe.
#     """
#     existing_perm = db.query(Permission).filter(Permission.name == name).first()
    
#     if existing_perm:
#         raise HTTPException(status_code=400, detail={"error": "El permiso ya existe", "name": name})

#     new_permission = Permission(name=name, description=description)
#     db.add(new_permission)
#     db.commit()
#     db.refresh(new_permission)
    
#     return new_permission  
