from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.modules import academico, gamificacion, microestudio  # noqa: F401 - registra modelos
from app.modules.academico.router import router as academico_router
from app.modules.gamificacion.router import router as gamificacion_router
from app.modules.microestudio.router import router as microestudio_router
from app.modules.video.router import router as video_router

app = FastAPI(
    title="StudyLock UNJBG API",
    description="Backend del sistema de microaprendizaje e interrupcion positiva (monolito modular).",
    version="0.1.0",
)

# La app Flutter/PWA puede correr en otro dispositivo de la red local.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def create_tables() -> None:
    # Crea las tablas en el motor configurado (SQLite en dev, MySQL en prod).
    # En produccion conviene usar el script database/init.sql + migraciones.
    Base.metadata.create_all(bind=engine)


@app.get("/health")
def health():
    return {"status": "ok", "servicio": "studylock-unjbg"}


app.include_router(academico_router)
app.include_router(microestudio_router)
app.include_router(gamificacion_router)
app.include_router(video_router)
