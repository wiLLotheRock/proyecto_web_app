"""Puertos (interfaces) que el modulo Academico expone a otros modulos.

Regla del monolito modular: ningun otro modulo toca las tablas de
academico directamente; solo consume estas interfaces.
"""
from typing import Protocol

from sqlalchemy.orm import Session

from app.shared.contracts import CursoResumen, MaterialResumen


class IContenido(Protocol):
    """Interfaz provista: acceso de solo lectura al contenido academico."""

    def listar_cursos(self, db: Session, id_estudiante: int) -> list[CursoResumen]: ...
    def listar_materiales(self, db: Session, id_curso: int) -> list[MaterialResumen]: ...
    def texto_materiales_curso(self, db: Session, id_curso: int) -> str: ...
    def materiales_pendientes_ia(self, db: Session, id_estudiante: int) -> list[MaterialResumen]: ...
