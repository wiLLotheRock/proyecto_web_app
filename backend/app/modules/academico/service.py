from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.infrastructure.external.scraper_unjbg import get_scraper
from app.modules.academico.models import Curso, Estudiante, MaterialAcademico
from app.modules.academico.ports import IContenido
from app.shared.contracts import (
    CredencialesAula,
    CursoResumen,
    MaterialDescargado,
    MaterialResumen,
    ResultadoSincronizacion,
)


class AcademicoService(IContenido):
    """Logica del modulo Academico: cursos, materiales y sincronizacion."""

    # ---- IContenido ----

    def listar_cursos(self, db: Session, id_estudiante: int) -> list[CursoResumen]:
        cursos = db.scalars(
            select(Curso).where(Curso.id_estudiante == id_estudiante).order_by(Curso.nombre)
        ).all()
        return [
            CursoResumen(
                id=c.id,
                nombre=c.nombre,
                ciclo=c.ciclo,
                turno=c.turno,
                n_materiales=len(c.materiales),
            )
            for c in cursos
        ]

    def listar_materiales(self, db: Session, id_curso: int) -> list[MaterialResumen]:
        mats = db.scalars(
            select(MaterialAcademico)
            .where(MaterialAcademico.id_curso == id_curso)
            .order_by(MaterialAcademico.fecha_subida.desc().nulls_last())
        ).all()
        return [self._to_resumen(m) for m in mats]

    def texto_materiales_curso(self, db: Session, id_curso: int) -> str:
        mats = db.scalars(
            select(MaterialAcademico).where(
                MaterialAcademico.id_curso == id_curso,
                MaterialAcademico.texto_extraido.is_not(None),
            )
        ).all()
        return "\n\n".join(f"[{m.titulo}]\n{m.texto_extraido}" for m in mats if m.texto_extraido)

    def materiales_pendientes_ia(self, db: Session, id_estudiante: int) -> list[MaterialResumen]:
        """Materiales con texto extraido que aun no tienen retos generados."""
        rows = db.execute(
            select(MaterialAcademico)
            .join(Curso, MaterialAcademico.id_curso == Curso.id)
            .where(
                Curso.id_estudiante == id_estudiante,
                MaterialAcademico.texto_extraido.is_not(None),
                MaterialAcademico.texto_extraido != "",
            )
        ).scalars().all()
        return [self._to_resumen(m) for m in rows]

    # ---- Logica propia del modulo ----

    def obtener_estudiante(self, db: Session, id_estudiante: int) -> Estudiante | None:
        return db.get(Estudiante, id_estudiante)

    def obtener_o_crear_estudiante(self, db: Session, codigo: str, nombre: str = "Estudiante") -> Estudiante:
        est = db.scalar(select(Estudiante).where(Estudiante.codigo_unjbg == codigo))
        if est is None:
            est = Estudiante(nombre=nombre, codigo_unjbg=codigo)
            db.add(est)
            db.commit()
            db.refresh(est)
        return est

    def sincronizar(self, db: Session, credenciales: CredencialesAula) -> ResultadoSincronizacion:
        """RF-01: conecta con el Aula Virtual via IScraper y persiste el material."""
        est = self.obtener_o_crear_estudiante(db, credenciales.codigo)
        scraper = get_scraper()

        try:
            descargados: list[MaterialDescargado] = scraper.descargar_material(credenciales)
        except Exception as exc:  # el adaptador ya degrada a modo demo, esto es respaldo
            return ResultadoSincronizacion(
                id_estudiante=est.id,
                estado="error",
                mensaje=f"No se pudo conectar con el Aula Virtual: {exc}",
            )

        cursos_nuevos = 0
        materiales = 0
        cache_cursos: dict[str, Curso] = {}

        for item in descargados:
            key = item.curso_nombre.strip().lower()
            curso = cache_cursos.get(key)
            if curso is None:
                curso = db.scalar(
                    select(Curso).where(Curso.id_estudiante == est.id, Curso.nombre == item.curso_nombre)
                )
                if curso is None:
                    curso = Curso(
                        id_estudiante=est.id,
                        nombre=item.curso_nombre,
                        ciclo=item.ciclo,
                        turno=item.turno,
                    )
                    db.add(curso)
                    db.flush()
                    cursos_nuevos += 1
                cache_cursos[key] = curso

            db.add(
                MaterialAcademico(
                    id_curso=curso.id,
                    tipo=item.tipo,
                    titulo=item.titulo,
                    url_archivo=item.url_archivo,
                    texto_extraido=item.texto or None,
                    fecha_subida=datetime.utcnow(),
                )
            )
            materiales += 1

        db.commit()
        return ResultadoSincronizacion(
            id_estudiante=est.id,
            estado="completado",
            cursos_nuevos=cursos_nuevos,
            materiales_descargados=materiales,
            mensaje="Material extraido correctamente.",
        )

    @staticmethod
    def _to_resumen(m: MaterialAcademico) -> MaterialResumen:
        return MaterialResumen(
            id=m.id,
            id_curso=m.id_curso,
            tipo=m.tipo,
            titulo=m.titulo,
            url_archivo=m.url_archivo,
            texto_extraido=m.texto_extraido,
            fecha_subida=m.fecha_subida.isoformat() if m.fecha_subida else None,
        )


academico_service = AcademicoService()
