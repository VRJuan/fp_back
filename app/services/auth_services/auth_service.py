import hashlib
import hmac
import secrets
from typing import Any

from fastapi import HTTPException, status
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.core.config import config
from app.models.role.role_model import Role
from app.models.user.user_model import User
from app.services.jwt_services.jwt_manager import create_local_jwt

PBKDF2_ALGORITHM = "sha256"
PBKDF2_ITERATIONS = 600000
SALT_BYTES = 16


def _encode_password(password: str, salt: bytes, iterations: int) -> str:
    derived_key = hashlib.pbkdf2_hmac(
        PBKDF2_ALGORITHM,
        password.encode("utf-8"),
        salt,
        iterations,
    )
    return derived_key.hex()


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(SALT_BYTES)
    return (
        f"pbkdf2_{PBKDF2_ALGORITHM}"
        f"${PBKDF2_ITERATIONS}"
        f"${salt.hex()}"
        f"${_encode_password(password, salt, PBKDF2_ITERATIONS)}"
    )


def verify_password(password: str, password_hash: str | None) -> bool:
    if not password_hash:
        return False

    try:
        scheme, iterations, salt_hex, expected_hash = password_hash.split("$", 3)
    except ValueError:
        return False

    if scheme != f"pbkdf2_{PBKDF2_ALGORITHM}":
        return False

    computed_hash = _encode_password(password, bytes.fromhex(salt_hex), int(iterations))
    return hmac.compare_digest(computed_hash, expected_hash)


def _get_role_payload(db: Session, user: User) -> tuple[str, list[str]]:
    role = db.query(Role).filter(Role.id == user.role).first()
    role_name = role.name if role else "Guest"
    permissions = [permission.name for permission in role.permissions] if role else []
    return role_name, permissions


def serialize_authenticated_user(db: Session, user: User) -> dict[str, Any]:
    role_name, permissions = _get_role_payload(db, user)
    return {
        "id": user.id,
        "email": user.email,
        "principal_name": user.principal_name,
        "display_name": user.display_name,
        "surname": user.surname,
        "role": role_name,
        "permissions": permissions,
        "password_configured": bool(user.password_hash),
    }


def authenticate_local_user(db: Session, username: str, password: str) -> dict[str, Any]:
    normalized = username.strip()
    lowered = normalized.lower()

    user = (
        db.query(User)
        .filter(
            or_(
                func.lower(User.email) == lowered,
                func.lower(User.principal_name) == lowered,
            )
        )
        .first()
    )

    if (
        user
        and not user.password_hash
        and config.SYSTEM_OWNER_EMAIL
        and config.SYSTEM_OWNER_PASSWORD
        and user.email
        and user.email.lower() == config.SYSTEM_OWNER_EMAIL.lower()
    ):
        user.password_hash = hash_password(config.SYSTEM_OWNER_PASSWORD)
        db.commit()
        db.refresh(user)

    if not user or not verify_password(password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales inválidas",
        )

    jwt_token = create_local_jwt(user)
    payload = {
        "user": serialize_authenticated_user(db, user),
        "local_jwt": jwt_token,
        "message": "Token válido",
    }
    return {"detail": payload}


def set_user_password(db: Session, user_id: int, new_password: str) -> dict[str, Any]:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Usuario con ID {user_id} no encontrado",
        )

    user.password_hash = hash_password(new_password)
    db.commit()
    db.refresh(user)

    return {
        "detail": "Contraseña actualizada correctamente",
        "user": serialize_authenticated_user(db, user),
    }
