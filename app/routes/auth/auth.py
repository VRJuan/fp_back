from fastapi import APIRouter, Depends

from app.middlewares.auth_middleware import get_current_user, get_db
from app.models.user.user_model import User
from app.schemas.auth_schemas import (
    LoginRequest,
    RegistrationInitRequest,
    VerifyRegistrationRequest,
)
from app.services.auth_services.auth_service import authenticate_local_user
from app.services.auth_services.registration_service import (
    create_registration_request,
    verify_registration_code,
)
from sqlalchemy.orm import Session

router = APIRouter(prefix="/login", tags=["auth"])


@router.post("/")
def login_and_issue_jwt(payload: LoginRequest, db: Session = Depends(get_db)):
    return authenticate_local_user(db, payload.username, payload.password)


@router.get("/validate-token")
def validate_token(current_user: User = Depends(get_current_user)):
    """
    Valida el JWT local del usuario.
    Si es válido, responde 200 OK.
    Si no, devuelve 401.
    """
    return {"detail": "Token válido"}


@router.post("/register/init")
def register_init(payload: RegistrationInitRequest, db: Session = Depends(get_db)):
    """
    Inicia el proceso de registro.
    Envía un código de verificación al correo del usuario.
    """
    return create_registration_request(
        db=db,
        email=payload.email,
        principal_name=payload.principal_name,
        full_name=payload.full_name,
    )


@router.post("/register/verify")
def register_verify(
    payload: VerifyRegistrationRequest, db: Session = Depends(get_db)
):
    """
    Verifica el código de registro y crea la cuenta del usuario.
    """
    result = verify_registration_code(
        db=db,
        email=payload.email,
        verification_code=payload.verification_code,
        password=payload.password,
    )
    return result

