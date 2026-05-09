import secrets
import string
from datetime import datetime, timezone, timedelta
from typing import Optional, Dict, Any

from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func, or_

from app.models.user.user_model import User
from app.models.registration_request_model import RegistrationRequest
from app.models.role.role_model import Role
from app.services.auth_services.auth_service import hash_password
from app.services.send_email.send_email_register import send_verification_code


def is_registration_expired(registration_request: Optional[RegistrationRequest]) -> bool:
    if not registration_request or not registration_request.expires_at:
        return False

    expires_at = registration_request.expires_at
    if expires_at.tzinfo is not None:
        expires_at = expires_at.replace(tzinfo=None)

    now = (datetime.now(timezone.utc) - timedelta(hours=5)).replace(tzinfo=None)
    return now > expires_at


def generate_verification_code(length: int = 6) -> str:
    """
    Genera un código de verificación numérico.

    Args:
        length: Longitud del código (por defecto 6 dígitos)

    Returns:
        Código numérico como string
    """
    return "".join(secrets.choice(string.digits) for _ in range(length))


def create_registration_request(
    db: Session,
    email: str,
    principal_name: str,
    full_name: str,
) -> Dict[str, Any]:
    """
    Crea una solicitud de registro y envía código de verificación.

    Args:
        db: Sesión de base de datos
        email: Email del usuario
        principal_name: Nombre de usuario único
        full_name: Nombre completo

    Returns:
        Dict con mensaje de confirmación

    Raises:
        HTTPException si el email o usuario ya existe
    """
    # Validar que email no exista en usuarios ni en registros pendientes
    existing_user = db.query(User).filter(func.lower(User.email) == email.lower()).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Este correo ya está registrado"
        )

    # Buscar registro pendiente existente
    existing_registration = db.query(RegistrationRequest).filter(
        func.lower(RegistrationRequest.email) == email.lower()
    ).first()

    if existing_registration and is_registration_expired(existing_registration):
        db.delete(existing_registration)
        db.commit()
        existing_registration = None

    # Buscar por principal_name
    existing_principal = db.query(User).filter(
        func.lower(User.principal_name) == principal_name.lower()
    ).first()

    if existing_principal:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Este nombre de usuario ya está registrado"
        )

    existing_principal_registration = db.query(RegistrationRequest).filter(
        func.lower(RegistrationRequest.principal_name) == principal_name.lower()
    ).first()

    if (
        existing_principal_registration
        and existing_principal_registration.id != (existing_registration.id if existing_registration else None)
        and is_registration_expired(existing_principal_registration)
    ):
        db.delete(existing_principal_registration)
        db.commit()
        existing_principal_registration = None

    if existing_registration and not existing_registration.is_verified:
        if existing_registration.principal_name.lower() != principal_name.lower():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Este correo ya está en proceso de registro con otro nombre de usuario"
            )

        existing_registration.full_name = full_name
        existing_registration.verification_code = generate_verification_code()
        existing_registration.created_at = datetime.now(timezone.utc) - timedelta(hours=5)
        existing_registration.expires_at = (
            datetime.now(timezone.utc) - timedelta(hours=5) + timedelta(hours=24)
        )
        db.commit()
        db.refresh(existing_registration)

        email_sent = send_verification_code(
            email,
            existing_registration.verification_code,
            full_name,
        )

        if not email_sent:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="No se pudo enviar el correo de verificación. Intenta nuevamente."
            )

        return {
            "message": f"Se envió un nuevo código de verificación a {email}. Revisa tu correo.",
            "registration_uuid": existing_registration.uuid,
        }

    if existing_principal_registration and not existing_principal_registration.is_verified:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Este nombre de usuario ya está en proceso de registro"
        )

    # Generar código de verificación
    verification_code = generate_verification_code()

    # Crear solicitud de registro
    registration_request = RegistrationRequest(
        email=email,
        principal_name=principal_name,
        full_name=full_name,
        verification_code=verification_code,
        is_verified=False,
        created_at=datetime.now(timezone.utc) - timedelta(hours=5),
        expires_at=datetime.now(timezone.utc) - timedelta(hours=5) + timedelta(hours=24),
    )

    db.add(registration_request)
    db.commit()
    db.refresh(registration_request)

    # Enviar correo con código
    email_sent = send_verification_code(email, verification_code, full_name)

    if not email_sent:
        # Eliminar el registro si el email no se envió
        db.delete(registration_request)
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="No se pudo enviar el correo de verificación. Intenta nuevamente."
        )

    return {
        "message": f"Código de verificación enviado a {email}. Revisa tu correo.",
        "registration_uuid": registration_request.uuid
    }


def verify_registration_code(
    db: Session,
    email: str,
    verification_code: str,
    password: str,
) -> Dict[str, Any]:
    """
    Verifica el código de registro y crea el usuario si es válido.

    Args:
        db: Sesión de base de datos
        email: Email del usuario
        verification_code: Código ingresado por el usuario
        password: Contraseña para la cuenta

    Returns:
        Dict con datos del usuario creado

    Raises:
        HTTPException si el código es inválido o ha expirado
    """
    # Buscar solicitud de registro
    registration_request = db.query(RegistrationRequest).filter(
        func.lower(RegistrationRequest.email) == email.lower()
    ).first()

    if not registration_request:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No se encontró solicitud de registro para este correo"
        )

    # Verificar que no esté ya validada
    if registration_request.is_verified:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Este registro ya ha sido verificado"
        )

    # Verificar que no haya expirado
    now = datetime.now(timezone.utc) - timedelta(hours=5)
    expires_at = registration_request.expires_at
    
    # Asegurar que ambos datetimes sean comparables (naive o aware)
    if expires_at and expires_at.tzinfo is not None:
        expires_at = expires_at.replace(tzinfo=None)
    now_naive = now.replace(tzinfo=None)
    
    if expires_at and now_naive > expires_at:
        db.delete(registration_request)
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El código de verificación ha expirado. Intenta registrarte nuevamente."
        )

    # Verificar el código (case-insensitive pero exacto)
    if verification_code.strip() != registration_request.verification_code:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Código de verificación incorrecto"
        )

    # Crear el usuario
    new_user = User(
        email=registration_request.email,
        principal_name=registration_request.principal_name,
        display_name=registration_request.full_name,
        surname="",
        password_hash=hash_password(password),
        role=5,  # Rol default (usuario común)
        job_title="",
        joining_date=datetime.now(timezone.utc) - timedelta(hours=5),
    )

    db.add(new_user)

    # Marcar registro como verificado
    registration_request.is_verified = True
    registration_request.verified_at = datetime.now(timezone.utc) - timedelta(hours=5)

    db.commit()
    db.refresh(new_user)

    return {
        "message": "Cuenta creada exitosamente",
        "user_id": new_user.id,
        "email": new_user.email,
        "principal_name": new_user.principal_name,
    }


def cleanup_expired_registrations(db: Session) -> int:
    """
    Elimina solicitudes de registro expiradas.

    Args:
        db: Sesión de base de datos

    Returns:
        Número de registros eliminados
    """
    now = datetime.now(timezone.utc) - timedelta(hours=5)
    deleted = db.query(RegistrationRequest).filter(
        RegistrationRequest.expires_at < now,
        RegistrationRequest.is_verified == False
    ).delete()
    db.commit()
    return deleted
