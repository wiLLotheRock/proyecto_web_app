from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.modules.academico.service import academico_service
from app.modules.gamificacion.service import gamificacion_service
from app.modules.microestudio.service import microestudio_service
from app.shared.contracts import DashboardOut

router = APIRouter(prefix="/api/v1/gamificacion", tags=["gamificacion"])


@router.get("/dashboard/{id_estudiante}", response_model=DashboardOut)
def dashboard(id_estudiante: int, db: Session = Depends(get_db)):
    """RF-08: racha, efectividad global y rendimiento por curso para ADV_01."""
    pendientes = len(microestudio_service.retos_cache(db, id_estudiante, limite=50))
    data = gamificacion_service.dashboard(db, id_estudiante, tarjetas_pendientes=pendientes)
    por_curso = data.pop("por_curso")

    # Resolver nombres via las interfaces de los otros modulos (sin tocar sus tablas).
    nombres = {c.id: c.nombre for c in academico_service.listar_cursos(db, id_estudiante)}
    estudiante = academico_service.obtener_estudiante(db, id_estudiante)

    return DashboardOut(
        **data,
        nombre_estudiante=estudiante.nombre if estudiante else None,
        por_curso=[
            {**pc, "nombre_curso": nombres.get(pc["id_curso"])} for pc in por_curso
        ],
    )
