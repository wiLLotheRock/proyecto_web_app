"""Puertos que el modulo Microestudio requiere de otros modulos."""
from typing import Protocol

from sqlalchemy.orm import Session

from app.shared.contracts import MaterialResumen


class IContenido(Protocol):
    """Interfaz requerida: lectura de material academico (la provee Academico)."""

    def listar_materiales(self, db: Session, id_curso: int) -> list[MaterialResumen]: ...
    def texto_materiales_curso(self, db: Session, id_curso: int) -> str: ...
    def materiales_pendientes_ia(self, db: Session, id_estudiante: int) -> list[MaterialResumen]: ...


class IIA(Protocol):
    """Interfaz requerida: generacion de preguntas con IA (la proveen los adaptadores externos)."""

    def generar_preguntas(self, texto: str, cantidad: int = 5) -> list[dict]: ...


class IProgreso(Protocol):
    """Interfaz requerida: notificar resultados a Gamificacion."""

    def registrar_resultado(self, db: Session, id_estudiante: int, id_curso: int | None, correcta: bool) -> None: ...
