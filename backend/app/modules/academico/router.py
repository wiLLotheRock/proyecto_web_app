from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.modules.academico.service import academico_service
from app.shared.contracts import CredencialesAula, ResultadoSincronizacion

router = APIRouter(prefix="/api/v1/academico", tags=["academico"])


@router.post("/sincronizar", response_model=ResultadoSincronizacion)
def sincronizar(credenciales: CredencialesAula, db: Session = Depends(get_db)):
    """RF-01: recibe credenciales, extrae material del Aula Virtual via IScraper."""
    return academico_service.sincronizar(db, credenciales)


@router.get("/estudiantes/{id_estudiante}/cursos")
def listar_cursos(id_estudiante: int, db: Session = Depends(get_db)):
    cursos = academico_service.listar_cursos(db, id_estudiante)
    if not cursos:
        raise HTTPException(status_code=404, detail="El estudiante no tiene cursos sincronizados")
    return cursos


@router.get("/cursos/{id_curso}/materiales")
def listar_materiales(id_curso: int, db: Session = Depends(get_db)):
    return academico_service.listar_materiales(db, id_curso)


@router.post("/estudiantes/{codigo}/obtener")
def obtener_estudiante(codigo: str, nombre: str = "Estudiante", db: Session = Depends(get_db)):
    est = academico_service.obtener_o_crear_estudiante(db, codigo, nombre)
    return {"id": est.id, "nombre": est.nombre, "codigo_unjbg": est.codigo_unjbg}
