from fastapi import APIRouter

# Importación de rutas desde los módulos correspondientes
from app.routes import home
from app.routes.auth import auth
from app.routes.roles_and_permissions import role_and_permissions
from app.routes.usuarios import usuarios
from app.routes.finances import finances
from app.routes.reports import reports

# Inicialización del enrutador principal
router = APIRouter()

# Inclusión de las rutas en el enrutador principal
router.include_router(auth.router)
router.include_router(home.router)
router.include_router(role_and_permissions.router)
router.include_router(usuarios.router)
router.include_router(finances.router)
router.include_router(reports.router)
