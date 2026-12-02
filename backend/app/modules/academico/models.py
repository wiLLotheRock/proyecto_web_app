from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Estudiante(Base):
    __tablename__ = "estudiante"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    nombre: Mapped[str] = mapped_column(String(120))
    codigo_unjbg: Mapped[str] = mapped_column(String(40), unique=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    cursos: Mapped[list["Curso"]] = relationship(back_populates="estudiante", cascade="all, delete-orphan")


class Curso(Base):
    __tablename__ = "curso"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    id_estudiante: Mapped[int] = mapped_column(ForeignKey("estudiante.id"), index=True)
    nombre: Mapped[str] = mapped_column(String(160))
    ciclo: Mapped[str | None] = mapped_column(String(20), nullable=True)
    turno: Mapped[str | None] = mapped_column(String(20), nullable=True)
    docente: Mapped[str | None] = mapped_column(String(120), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    estudiante: Mapped[Estudiante] = relationship(back_populates="cursos")
    materiales: Mapped[list["MaterialAcademico"]] = relationship(back_populates="curso", cascade="all, delete-orphan")


class MaterialAcademico(Base):
    __tablename__ = "material_academico"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    id_curso: Mapped[int] = mapped_column(ForeignKey("curso.id"), index=True)
    tipo: Mapped[str] = mapped_column(String(40))  # silabo | presentacion | guia | pdf
    titulo: Mapped[str] = mapped_column(String(255))
    url_archivo: Mapped[str | None] = mapped_column(String(500), nullable=True)
    texto_extraido: Mapped[str | None] = mapped_column(Text, nullable=True)
    fecha_subida: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    curso: Mapped[Curso] = relationship(back_populates="materiales")
