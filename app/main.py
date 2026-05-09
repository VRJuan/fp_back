from fastapi import FastAPI
from app.routes import router
from app.core.config import config
from fastapi.middleware.cors import CORSMiddleware

# Instancia de FastAPI
app = FastAPI(
    title=config.APP_NAME,
    description="API de gestión de finanzas personales. Gestión de usuarios, movimientos financieros e informes.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

#  Iniciar la API
app.include_router(router, prefix="/api")
print("🚀 API Iniciada correctamente")
