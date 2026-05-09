from fastapi import Depends, HTTPException, status, Header
from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.models.user.user_model import User
from app.models.role.role_model import Role, Permission
from app.services.jwt_services.jwt_manager import decode_jwt

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_current_user(authorization: str = Header(None), db: Session = Depends(get_db)) -> User:
    if not authorization:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token no proporcionado")

    token = authorization.replace("Bearer ", "").strip()
    decoded = decode_jwt(token)  # aquí ya lanza excepciones si hay error

    user = db.query(User).filter(User.email == decoded["email"]).first()

    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Usuario no encontrado")

    return user


def require_permission(required_permission: str, *, modulo: str = "", action: str = ""):
    """
    Middleware para verificar si el usuario tiene el permiso requerido.
    """
    def validator(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
        role = db.query(Role).filter(Role.id == user.role).first()

        if not role:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Rol no encontrado")

        # Verificar si el usuario tiene el permiso requerido
        permission_names = [perm.name for perm in role.permissions]
        if required_permission not in permission_names:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Acceso denegado. Tu rol actual es '{role.name}', pero se requiere el permiso '{required_permission}'."
            )

        return True
    return validator
