import json
from datetime import date, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.infrastructure.external.ia_client import get_ia_client
from app.modules.academico.service import academico_service
from app.modules.microestudio.models import AppRestringida, RetoMicroaprendizaje, Respuesta
from app.shared.contracts import EvaluarResponse, RetoOut


class MicroestudioService:
    """RF-02 generacion con IA, RF-05 retos cache, RF-06 evaluacion, RF-07 repeticion espaciada."""

    def __init__(self, contenido=academico_service, progreso=None):
        # IContenido y IProgreso se inyectan para respetar las fronteras del modulo.
        self._contenido = contenido
        self._progreso = progreso

    def generar_retos(self, db: Session, id_estudiante: int, id_curso: int | None, cantidad: int = 10) -> list[RetoOut]:
        ia = get_ia_client()
        creados: list[RetoMicroaprendizaje] = []

        if id_curso is not None:
            textos = [(id_curso, self._contenido.texto_materiales_curso(db, id_curso))]
        else:
            textos = []
            for mat in self._contenido.materiales_pendientes_ia(db, id_estudiante):
                if mat.texto_extraido:
                    textos.append((mat.id_curso, mat.texto_extraido))

        for curso_id, texto in textos:
            if len(creados) >= cantidad or len(texto.strip()) < 200:
                continue
            preguntas = ia.generar_preguntas(texto, cantidad=min(5, cantidad - len(creados)))
            for p in preguntas:
                opciones = [o.model_dump() for o in p.opciones]
                reto = RetoMicroaprendizaje(
                    id_estudiante=id_estudiante,
                    id_curso=curso_id,
                    tipo="quiz",
                    enunciado=p.enunciado,
                    opciones=json.dumps(opciones, ensure_ascii=False),
                    explicacion=p.explicacion or None,
                    proximo_repaso=date.today(),
                    intervalo_dias=1,
                )
                db.add(reto)
                creados.append(reto)

        db.commit()
        for r in creados:
            db.refresh(r)
        return [self._to_out(r) for r in creados]

    def retos_cache(self, db: Session, id_estudiante: int, limite: int = 20) -> list[RetoOut]:
        """RF-05: lote de retos priorizados por repeticion espaciada para la cache local."""
        hoy = date.today()
        retos = db.scalars(
            select(RetoMicroaprendizaje)
            .where(RetoMicroaprendizaje.id_estudiante == id_estudiante)
            .where((RetoMicroaprendizaje.proximo_repaso.is_(None)) | (RetoMicroaprendizaje.proximo_repaso <= hoy))
            .order_by(RetoMicroaprendizaje.proximo_repaso.asc().nulls_first())
            .limit(limite)
        ).all()
        return [self._to_out(r) for r in retos]

    def evaluar(self, db: Session, id_estudiante: int, id_reto: int, respuesta: int) -> EvaluarResponse:
        """RF-06 + RF-07: evalua, reprograma repaso y notifica a Gamificacion via IProgreso."""
        reto = db.get(RetoMicroaprendizaje, id_reto)
        if reto is None or reto.id_estudiante != id_estudiante:
            from fastapi import HTTPException
            raise HTTPException(status_code=404, detail="Reto no encontrado")

        opciones = json.loads(reto.opciones)
        if respuesta < 0 or respuesta >= len(opciones):
            from fastapi import HTTPException
            raise HTTPException(status_code=400, detail="Opcion invalida")

        correcta = bool(opciones[respuesta].get("es_correcta"))
        idx_correcta = next(i for i, o in enumerate(opciones) if o.get("es_correcta"))

        db.add(Respuesta(id_estudiante=id_estudiante, id_reto=id_reto, respuesta_elegida=respuesta, correcta=correcta))

        # Repeticion espaciada simplificada (intervalos crecientes si acierta)
        reto.veces_vista += 1
        if correcta:
            reto.veces_acertada += 1
            reto.intervalo_dias = min(reto.intervalo_dias * 2, 30)
        else:
            reto.intervalo_dias = 1
        reto.proximo_repaso = date.today() + timedelta(days=reto.intervalo_dias)

        if self._progreso is not None:
            self._progreso.registrar_resultado(db, id_estudiante, reto.id_curso, correcta)

        db.commit()
        return EvaluarResponse(
            correcta=correcta,
            respuesta_correcta=idx_correcta,
            explicacion=reto.explicacion or "",
            proximo_repaso=reto.proximo_repaso.isoformat(),
        )

    # ---- Apps restringidas (RF-03, RF-04) ----

    def listar_apps(self, db: Session, id_estudiante: int) -> list[dict]:
        apps = db.scalars(
            select(AppRestringida).where(AppRestringida.id_estudiante == id_estudiante)
        ).all()
        return [
            {"id": a.id, "package_name": a.package_name, "nombre": a.nombre,
             "categoria": a.categoria, "estado_bloqueo": a.estado_bloqueo}
            for a in apps
        ]

    def guardar_apps(self, db: Session, id_estudiante: int, apps: list[dict]) -> list[dict]:
        """Reemplaza la lista de apps restringidas del estudiante."""
        for a in db.scalars(select(AppRestringida).where(AppRestringida.id_estudiante == id_estudiante)).all():
            db.delete(a)
        for item in apps:
            db.add(AppRestringida(
                id_estudiante=id_estudiante,
                package_name=item["package_name"],
                nombre=item.get("nombre", item["package_name"]),
                categoria=item.get("categoria"),
                estado_bloqueo=item.get("estado_bloqueo", True),
            ))
        db.commit()
        return self.listar_apps(db, id_estudiante)

    @staticmethod
    def _to_out(r: RetoMicroaprendizaje) -> RetoOut:
        return RetoOut(
            id=r.id,
            id_curso=r.id_curso,
            tipo=r.tipo,
            enunciado=r.enunciado,
            opciones=json.loads(r.opciones),
            proximo_repaso=r.proximo_repaso.isoformat() if r.proximo_repaso else None,
        )


from app.modules.gamificacion.service import gamificacion_service  # noqa: E402

microestudio_service = MicroestudioService(progreso=gamificacion_service)
