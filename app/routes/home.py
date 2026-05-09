from fastapi import APIRouter
from app.core.config import config
router = APIRouter()

@router.get("/")
def path_base():
    return {
        "detail":"Ruta raiz de la APP",
        "app_name": config.APP_NAME,  
    }