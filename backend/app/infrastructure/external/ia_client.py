"""Adaptador IIA: generacion de preguntas/resumenes/flashcards con IA.

Usa cualquier endpoint compatible con OpenAI (OpenAI, Gemini via su capa de
compatibilidad, Ollama local, etc.) configurado por OPENAI_BASE_URL /
OPENAI_API_KEY / IA_MODEL. Si no hay API key, opera en modo demo devolviendo
preguntas generadas localmente a partir del texto fuente.
"""
import json
import logging
import re

import httpx

from app.config import get_settings
from app.shared.contracts import Opcion, PreguntaGenerada

logger = logging.getLogger(__name__)

PROMPT_SISTEMA = (
    "Eres un asistente academico. Genera preguntas de opcion multiple basadas "
    "EXCLUSIVAMENTE en el texto entregado. Responde solo JSON valido con la "
    "forma: {\"preguntas\": [{\"enunciado\": str, \"opciones\": "
    "[{\"texto\": str, \"es_correcta\": bool}], \"explicacion\": str}]}. "
    "No inventes datos que no esten en el texto."
)


class IaClient:
    """Implementacion de IIA contra una API compatible con OpenAI."""

    def __init__(self):
        self._settings = get_settings()

    @property
    def _disponible(self) -> bool:
        return bool(self._settings.openai_api_key)

    def generar_preguntas(self, texto: str, cantidad: int = 5) -> list[PreguntaGenerada]:
        texto = (texto or "").strip()
        if not texto:
            return []
        if not self._disponible:
            logger.info("IA no configurada; generando preguntas en modo demo")
            return self._demo_preguntas(texto, cantidad)
        return self._generar_openai_compatible(texto, cantidad)

    def _generar_openai_compatible(self, texto: str, cantidad: int) -> list[PreguntaGenerada]:
        url = f"{self._settings.openai_base_url.rstrip('/')}/chat/completions"
        payload = {
            "model": self._settings.ia_model,
            "messages": [
                {"role": "system", "content": PROMPT_SISTEMA},
                {"role": "user", "content": f"Genera {cantidad} preguntas del siguiente texto:\n\n{texto[:12000]}"},
            ],
            "response_format": {"type": "json_object"},
            "temperature": 0.3,
        }
        headers = {"Authorization": f"Bearer {self._settings.openai_api_key}"}

        with httpx.Client(timeout=60.0) as client:
            resp = client.post(url, json=payload, headers=headers)
            resp.raise_for_status()
            contenido = resp.json()["choices"][0]["message"]["content"]

        data = json.loads(self._extraer_json(contenido))
        preguntas = []
        for p in data.get("preguntas", [])[:cantidad]:
            opciones = [Opcion(texto=o["texto"], es_correcta=bool(o.get("es_correcta"))) for o in p.get("opciones", [])]
            if opciones and any(o.es_correcta for o in opciones):
                preguntas.append(PreguntaGenerada(
                    enunciado=p["enunciado"], opciones=opciones,
                    explicacion=p.get("explicacion", ""),
                ))
        return preguntas

    # ---- Modo demo: preguntas generadas localmente desde el texto fuente ----

    @staticmethod
    def _demo_preguntas(texto: str, cantidad: int) -> list[PreguntaGenerada]:
        oraciones = [s.strip() for s in re.split(r"(?<=[.!?])\s+", texto) if len(s.strip()) > 40]
        preguntas: list[PreguntaGenerada] = []
        for i, oracion in enumerate(oraciones[:cantidad]):
            frase = oracion[:140].rsplit(" ", 1)[0] + "…"
            preguntas.append(PreguntaGenerada(
                enunciado=f"Segun el material de clase, completa: {frase}",
                opciones=[
                    Opcion(texto="La afirmacion es correcta segun el material", es_correcta=True),
                    Opcion(texto="La afirmacion es incorrecta segun el material", es_correcta=False),
                    Opcion(texto="El material no menciona este punto", es_correcta=False),
                    Opcion(texto="Ninguna de las anteriores", es_correcta=False),
                ],
                explicacion=oracion[:300],
            ))
        return preguntas

    @staticmethod
    def _extraer_json(texto: str) -> str:
        match = re.search(r"\{.*\}", texto, re.DOTALL)
        return match.group(0) if match else texto


_ia: IaClient | None = None


def get_ia_client() -> IaClient:
    global _ia
    if _ia is None:
        _ia = IaClient()
    return _ia
