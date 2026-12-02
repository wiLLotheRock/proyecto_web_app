from typing import Any

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.modules.microestudio.service import microestudio_service
from app.shared.contracts import EvaluarRequest, EvaluarResponse, GenerarRetosRequest, RetoOut

router = APIRouter(prefix="/api/v1/microestudio", tags=["microestudio"])


class AppsRequest(BaseModel):
    id_estudiante: int
    apps: list[dict[str, Any]]


@router.post("/generar-retos", response_model=list[RetoOut])
def generar_retos(req: GenerarRetosRequest, db: Session = Depends(get_db)):
    """RF-02: genera bancos de preguntas con IA a partir del material del curso."""
    return microestudio_service.generar_retos(db, req.id_estudiante, req.id_curso, req.cantidad)


@router.get("/retos-cache/{id_estudiante}", response_model=list[RetoOut])
def retos_cache(id_estudiante: int, limite: int = 20, db: Session = Depends(get_db)):
    """RF-05: retos priorizados por repeticion espaciada para la cache local del dispositivo."""
    return microestudio_service.retos_cache(db, id_estudiante, limite)


@router.post("/evaluar", response_model=EvaluarResponse)
def evaluar(req: EvaluarRequest, db: Session = Depends(get_db)):
    """RF-06/RF-07: evalua respuesta, devuelve solucion explicativa y reprograma repaso."""
    return microestudio_service.evaluar(db, req.id_estudiante, req.id_reto, req.respuesta)


@router.get("/apps/{id_estudiante}")
def listar_apps(id_estudiante: int, db: Session = Depends(get_db)):
    """RF-03: apps de entretenimiento configuradas por el estudiante."""
    return microestudio_service.listar_apps(db, id_estudiante)


@router.put("/apps/{id_estudiante}")
def guardar_apps(id_estudiante: int, req: AppsRequest, db: Session = Depends(get_db)):
    return microestudio_service.guardar_apps(db, id_estudiante, req.apps)
