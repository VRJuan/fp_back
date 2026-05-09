from pydantic import BaseModel, Field, EmailStr


class LoginRequest(BaseModel):
    username: str = Field(..., min_length=1, max_length=255)
    password: str = Field(..., min_length=1, max_length=255)


class SetPasswordRequest(BaseModel):
    new_password: str = Field(..., min_length=8, max_length=255)


class RegistrationInitRequest(BaseModel):
    """Solicitud inicial de registro - envía código de verificación"""
    email: EmailStr = Field(..., description="Correo electrónico del usuario")
    principal_name: str = Field(..., min_length=3, max_length=255, description="Nombre de usuario único")
    full_name: str = Field(..., min_length=2, max_length=255, description="Nombre completo del usuario")


class VerifyRegistrationRequest(BaseModel):
    """Verificación de código y creación de cuenta"""
    email: EmailStr = Field(..., description="Correo electrónico del usuario")
    verification_code: str = Field(..., min_length=6, max_length=6, description="Código de 6 dígitos")
    password: str = Field(..., min_length=8, max_length=255, description="Contraseña de la cuenta")