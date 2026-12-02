"""Adaptador PixVerse: generacion de video/imagenes con IA.

Docs: https://docs.platform.pixverse.ai/

Flujo: POST /openapi/v2/video/text/generate devuelve Resp.video_id;
luego GET /openapi/v2/video/result/{video_id} devuelve status
(1=completado, 5=generando, 7=moderacion fallida, 8=fallido) y Resp.url.

Headers requeridos en cada request:
  API-KEY      -> tu API key (nunca exponer en el frontend)
  Ai-trace-id  -> UUID nuevo por request (trazabilidad, NO es idempotencia)
"""
import logging
import uuid
from typing import Any

import httpx

from app.config import get_settings
from app.shared.contracts import VideoGenerado

logger = logging.getLogger(__name__)

# Codigos de estado devueltos por /video/result/{video_id}
ESTADOS = {
    1: "completado",
    5: "generando",
    7: "moderacion_fallida",
    8: "fallido",
}

MODELOS_VALIDOS = {"v6-max", "c1", "v6", "v3.5", "v4", "v4.5", "v5", "v5-fast", "v5.5", "v5.6"}


class PixVerseClient:
    def __init__(self):
        self._settings = get_settings()

    def _headers(self) -> dict[str, str]:
        return {
            "API-KEY": self._settings.pixverse_api_key,
            "Ai-trace-id": str(uuid.uuid4()),
            "Content-Type": "application/json",
        }

    @property
    def configurado(self) -> bool:
        return bool(self._settings.pixverse_api_key)

    def generar_video(
        self,
        prompt: str,
        model: str = "v5.6",
        duration: int = 5,
        quality: str = "720p",
        aspect_ratio: str = "16:9",
        **params: Any,
    ) -> VideoGenerado:
        """Crea una tarea text-to-video. Devuelve el video_id para consultar estado."""
        if not self.configurado:
            logger.warning("PIXVERSE_API_KEY no configurada; se omite la llamada")
            return VideoGenerado(task_id="", estado="sin_configurar")
        if model not in MODELOS_VALIDOS:
            model = "v5.6"

        payload = {
            "model": model,
            "prompt": prompt[:5000],
            "duration": max(1, min(15, duration)),
            "quality": quality,
            "aspect_ratio": aspect_ratio,
        }
        payload.update(params)

        with httpx.Client(timeout=30.0) as client:
            resp = client.post(
                f"{self._settings.pixverse_base_url}/openapi/v2/video/text/generate",
                json=payload,
                headers=self._headers(),
            )
            resp.raise_for_status()
            data = resp.json()

        if data.get("ErrCode") != 0:
            raise RuntimeError(f"PixVerse ErrCode={data.get('ErrCode')}: {data.get('ErrMsg')}")

        video_id = str(data.get("Resp", {}).get("video_id", ""))
        return VideoGenerado(task_id=video_id, estado="generando")

    def consultar_estado(self, video_id: str) -> VideoGenerado:
        """GET /openapi/v2/video/result/{video_id}"""
        if not self.configurado:
            return VideoGenerado(task_id=video_id, estado="sin_configurar")

        with httpx.Client(timeout=30.0) as client:
            resp = client.get(
                f"{self._settings.pixverse_base_url}/openapi/v2/video/result/{video_id}",
                headers=self._headers(),
            )
            resp.raise_for_status()
            data = resp.json()

        if data.get("ErrCode") != 0:
            raise RuntimeError(f"PixVerse ErrCode={data.get('ErrCode')}: {data.get('ErrMsg')}")

        resp_data = data.get("Resp", {})
        status_code = resp_data.get("status")
        return VideoGenerado(
            task_id=video_id,
            estado=ESTADOS.get(status_code, f"desconocido({status_code})"),
            video_url=resp_data.get("url") if status_code == 1 else None,
        )


_pixverse: PixVerseClient | None = None


def get_pixverse_client() -> PixVerseClient:
    global _pixverse
    if _pixverse is None:
        _pixverse = PixVerseClient()
    return _pixverse
