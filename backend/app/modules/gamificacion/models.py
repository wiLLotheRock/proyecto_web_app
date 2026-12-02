from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class EstadisticaProgreso(Base):
    __tablename__ = "estadistica_progreso"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    id_estudiante: Mapped[int] = mapped_column(Integer, unique=True, index=True)
    racha_dias: Mapped[int] = mapped_column(Integer, default=0)
    ultimo_dia_activo: Mapped[date | None] = mapped_column(Date, nullable=True)
    total_respuestas: Mapped[int] = mapped_column(Integer, default=0)
    total_aciertos: Mapped[int] = mapped_column(Integer, default=0)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class SesionEstudio(Base):
    __tablename__ = "sesion_estudio"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    id_estudiante: Mapped[int] = mapped_column(Integer, index=True)
    id_curso: Mapped[int | None] = mapped_column(Integer, nullable=True)
    iniciada_en: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    finalizada_en: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    total_preguntas: Mapped[int] = mapped_column(Integer, default=0)
    aciertos: Mapped[int] = mapped_column(Integer, default=0)


class EstadisticaCurso(Base):
    """Agregado por curso. id_curso es referencia logica al modulo Academico."""

    __tablename__ = "estadistica_curso"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    id_estudiante: Mapped[int] = mapped_column(Integer, index=True)
    id_curso: Mapped[int] = mapped_column(Integer, index=True)
    total_respuestas: Mapped[int] = mapped_column(Integer, default=0)
    total_aciertos: Mapped[int] = mapped_column(Integer, default=0)


class Recordatorio(Base):
    __tablename__ = "recordatorio"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    id_estudiante: Mapped[int] = mapped_column(Integer, index=True)
    mensaje: Mapped[str] = mapped_column(String(255))
    programado_para: Mapped[datetime] = mapped_column(DateTime)
    enviado: Mapped[bool] = mapped_column(Boolean, default=False)
