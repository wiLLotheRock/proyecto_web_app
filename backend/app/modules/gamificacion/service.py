from datetime import date, datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.gamificacion.models import EstadisticaCurso, EstadisticaProgreso, SesionEstudio


class GamificacionService:
    """RF-08: racha, porcentaje de aciertos y progreso por curso."""

    # ---- IProgreso (implementacion del puerto) ----

    def registrar_resultado(self, db: Session, id_estudiante: int, id_curso: int | None, correcta: bool) -> None:
        hoy = date.today()
        stats = db.scalar(select(EstadisticaProgreso).where(EstadisticaProgreso.id_estudiante == id_estudiante))
        if stats is None:
            stats = EstadisticaProgreso(
                id_estudiante=id_estudiante,
                racha_dias=0,
                total_respuestas=0,
                total_aciertos=0,
            )
            db.add(stats)

        stats.total_respuestas += 1
        if correcta:
            stats.total_aciertos += 1
        if stats.ultimo_dia_activo != hoy:
            ayer = hoy.fromordinal(hoy.toordinal() - 1)
            stats.racha_dias = stats.racha_dias + 1 if stats.ultimo_dia_activo == ayer else 1
            stats.ultimo_dia_activo = hoy

        if id_curso is not None:
            curso_stats = db.scalar(
                select(EstadisticaCurso).where(
                    EstadisticaCurso.id_estudiante == id_estudiante,
                    EstadisticaCurso.id_curso == id_curso,
                )
            )
            if curso_stats is None:
                curso_stats = EstadisticaCurso(
                    id_estudiante=id_estudiante, id_curso=id_curso,
                    total_respuestas=0, total_aciertos=0,
                )
                db.add(curso_stats)
            curso_stats.total_respuestas += 1
            if correcta:
                curso_stats.total_aciertos += 1

    # ---- Consultas para el dashboard ----

    def dashboard(self, db: Session, id_estudiante: int, tarjetas_pendientes: int = 0) -> dict:
        stats = db.scalar(select(EstadisticaProgreso).where(EstadisticaProgreso.id_estudiante == id_estudiante))
        total = stats.total_respuestas if stats else 0
        aciertos = stats.total_aciertos if stats else 0

        por_curso_rows = db.execute(
            select(EstadisticaCurso.id_curso, EstadisticaCurso.total_respuestas, EstadisticaCurso.total_aciertos)
            .where(EstadisticaCurso.id_estudiante == id_estudiante)
        ).all()

        por_curso = [
            {
                "id_curso": cid,
                "porcentaje_aciertos": round(100 * ac / t, 1) if t else 0.0,
                "total_respuestas": t,
            }
            for cid, t, ac in por_curso_rows
        ]

        return {
            "id_estudiante": id_estudiante,
            "racha_dias": stats.racha_dias if stats else 0,
            "porcentaje_aciertos": round(100 * aciertos / total, 1) if total else 0.0,
            "total_respuestas": total,
            "tarjetas_pendientes": tarjetas_pendientes,
            "por_curso": por_curso,
        }

    def registrar_sesion(self, db: Session, id_estudiante: int, id_curso: int | None) -> SesionEstudio:
        sesion = SesionEstudio(id_estudiante=id_estudiante, id_curso=id_curso)
        db.add(sesion)
        db.commit()
        db.refresh(sesion)
        return sesion

    def cerrar_sesion(self, db: Session, id_sesion: int, total_preguntas: int, aciertos: int) -> None:
        sesion = db.get(SesionEstudio, id_sesion)
        if sesion:
            sesion.finalizada_en = datetime.utcnow()
            sesion.total_preguntas = total_preguntas
            sesion.aciertos = aciertos
            db.commit()


gamificacion_service = GamificacionService()
