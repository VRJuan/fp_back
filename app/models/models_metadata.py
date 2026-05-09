from app.core.database import Base

# Aquí importas directamente las clases de los modelos esenciales
from app.models.user.user_model import User
from app.models.role.role_model import Role, Permission, RolePermission
from app.models.registration_request_model import RegistrationRequest
from app.models.financial_movement.financial_movement_model import FinancialMovement

# Centralizamos los metadatos (sin cambios)
target_metadata = Base.metadata
