"""Modulo Video: generacion de videos educativos con PixVerse (integracion futura).

Envuelve el adaptador IVideo para exponer endpoints REST sin acoplar el
resto del sistema al proveedor.
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.infrastructure.external.pixverse_client import get_pixverse_client
from app.shared.contracts import VideoGenerado

router = APIRouter(prefix="/api/v1/video", tags=["video"])


class GenerarVideoRequest(BaseModel):
    prompt: str = Field(min_length=3, max_length=5000)
    model: str = "v5.6"
    duration: int = Field(default=5, ge=1, le=15)
    quality: str = "720p"
    aspect_ratio: str = "16:9"


@router.post("/generar", response_model=VideoGenerado)
def generar_video(req: GenerarVideoRequest):
    """Crea una tarea de generacion de video. Devuelve video_id para consultar."""
    client = get_pixverse_client()
    if not client.configurado:
        raise HTTPException(status_code=503, detail="PIXVERSE_API_KEY no configurada")
    try:
        return client.generar_video(
            req.prompt, model=req.model, duration=req.duration,
            quality=req.quality, aspect_ratio=req.aspect_ratio,
        )
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc))


@router.get("/resultado/{video_id}", response_model=VideoGenerado)
def resultado_video(video_id: str):
    """Consulta el estado de una tarea. Cuando estado='completado', video_url tiene el MP4."""
    try:
        return get_pixverse_client().consultar_estado(video_id)
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc))
