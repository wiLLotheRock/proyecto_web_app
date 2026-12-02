"""Puerto que Gamificacion expone a otros modulos."""
from typing import Protocol

from sqlalchemy.orm import Session


class IProgreso(Protocol):
    def registrar_resultado(self, db: Session, id_estudiante: int, id_curso: int | None, correcta: bool) -> None: ...
