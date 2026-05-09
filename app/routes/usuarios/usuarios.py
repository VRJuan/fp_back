from fastapi import APIRouter, HTTPException, Query
from typing import Optional

from fastapi.params import Depends
from app.services.usuarios_services.usuarios_services import get_all_users_service, update_user_profile_service
from app.middlewares.auth_middleware import require_permission
from app.middlewares.auth_middleware import get_db
from app.schemas.auth_schemas import SetPasswordRequest
from app.schemas.user_schemas import UserUpdate
from app.services.auth_services.auth_service import set_user_password
from sqlalchemy.orm import Session

router = APIRouter(prefix="/usuarios", tags=["Usuarios"])

@router.get("/", dependencies=[Depends(require_permission("usuarios-view", modulo="Usuarios", action="Ver"))])
def get_all_users(
    id: Optional[int] = Query(None),
    principal_name: Optional[str] = Query(None),
    email: Optional[str] = Query(None),
    # job_title: Optional[str] = Query(None),
    # role_id: Optional[int] = Query(None),
):
    """
    Retorna todos los usuarios, con posibilidad de filtrar.
    """
    filters = {
        "id": id,
        "principal_name": principal_name,
        "email": email,
        # "job_title": job_title,
        # "role_id": role_id,
    }

    try:
        users = get_all_users_service(filters)
        return {"total": len(users), "items": users}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error al obtener usuarios: {str(e)}")


@router.post(
    "/{user_id}/set-password",
    dependencies=[Depends(require_permission("role-assign-to-user", modulo="Usuarios", action="Configurar password"))],
)
def set_password_for_user(
    user_id: int,
    payload: SetPasswordRequest,
    db: Session = Depends(get_db),
):
    return set_user_password(db, user_id, payload.new_password)


@router.put("/{user_id}/update-profile")
def update_profile(
    user_id: int,
    payload: UserUpdate,
    db: Session = Depends(get_db),
):
    """
    Actualiza el perfil del usuario autenticado.
    Permite cambiar: principal_name, email, display_name.
    Valida que no existan duplicados de username o email.
    """
    update_data = payload.model_dump(exclude_unset=True)
    return update_user_profile_service(user_id, update_data, db)
