import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.api.routes import router
from app.core.config import settings

app = FastAPI(
    title="MedCon API",
    description="Backend API para a plataforma de agendamento e consultas MedCon",
    version="1.0.0",
)

# Configuração do CORS para permitir requisições do Expo / React Native
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Garante a criação do diretório de uploads e monta a rota estática /uploads
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")

# Inclui as rotas /v1 da aplicação
app.include_router(router)


@app.get("/")
def root():
    return {"status": "ok", "message": "API MedCon rodando com sucesso!"}