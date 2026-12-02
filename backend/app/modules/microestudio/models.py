from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class RetoMicroaprendizaje(Base):
    __tablename__ = "reto_microaprendizaje"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    id_estudiante: Mapped[int] = mapped_column(Integer, index=True)  # id logico del modulo Academico
    id_curso: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)
    id_material: Mapped[int | None] = mapped_column(Integer, nullable=True)
    tipo: Mapped[str] = mapped_column(String(20), default="quiz")  # quiz | flashcard | verdadero_falso
    enunciado: Mapped[str] = mapped_column(Text)
    opciones: Mapped[str] = mapped_column(Text)  # JSON: [{"texto": ..., "es_correcta": bool}]
    explicacion: Mapped[str | None] = mapped_column(Text, nullable=True)
    # Repeticion espaciada (RF-07): estado por estudiante
    proximo_repaso: Mapped[date | None] = mapped_column(Date, nullable=True)
    intervalo_dias: Mapped[int] = mapped_column(Integer, default=1)
    veces_vista: Mapped[int] = mapped_column(Integer, default=0)
    veces_acertada: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    respuestas: Mapped[list["Respuesta"]] = relationship(back_populates="reto", cascade="all, delete-orphan")


class AppRestringida(Base):
    __tablename__ = "app_restringida"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    id_estudiante: Mapped[int] = mapped_column(Integer, index=True)
    package_name: Mapped[str] = mapped_column(String(150))
    nombre: Mapped[str] = mapped_column(String(120))
    categoria: Mapped[str | None] = mapped_column(String(60), nullable=True)  # redes_sociales | juegos | video
    estado_bloqueo: Mapped[bool] = mapped_column(Boolean, default=True)


class Respuesta(Base):
    __tablename__ = "respuesta"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    id_estudiante: Mapped[int] = mapped_column(Integer, index=True)
    id_reto: Mapped[int] = mapped_column(ForeignKey("reto_microaprendizaje.id"), index=True)
    respuesta_elegida: Mapped[int] = mapped_column(Integer)
    correcta: Mapped[bool] = mapped_column(Boolean)
    fecha: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    reto: Mapped[RetoMicroaprendizaje] = relationship(back_populates="respuestas")
