from pydantic import BaseModel, Field


# ---- DTOs del modulo Academico (IContenido) ----

class MaterialResumen(BaseModel):
    id: int
    id_curso: int
    tipo: str
    titulo: str
    url_archivo: str | None = None
    texto_extraido: str | None = None
    fecha_subida: str | None = None


class CursoResumen(BaseModel):
    id: int
    nombre: str
    ciclo: str | None = None
    turno: str | None = None
    n_materiales: int = 0
    n_preguntas: int = 0


class ResultadoSincronizacion(BaseModel):
    id_estudiante: int
    estado: str
    cursos_nuevos: int = 0
    materiales_descargados: int = 0
    mensaje: str = ""


# ---- DTOs del modulo Microestudio ----

class Opcion(BaseModel):
    texto: str
    es_correcta: bool = False


class RetoOut(BaseModel):
    id: int
    id_curso: int | None = None
    nombre_curso: str | None = None
    tipo: str
    enunciado: str
    opciones: list[dict]
    proximo_repaso: str | None = None


class EvaluarRequest(BaseModel):
    id_estudiante: int
    id_reto: int
    respuesta: int = Field(ge=0)


class EvaluarResponse(BaseModel):
    correcta: bool
    respuesta_correcta: int
    explicacion: str
    proximo_repaso: str


class GenerarRetosRequest(BaseModel):
    id_estudiante: int
    id_curso: int | None = None
    cantidad: int = 10


# ---- DTOs del modulo Gamificacion ----

class CursoProgreso(BaseModel):
    id_curso: int
    nombre_curso: str | None = None
    porcentaje_aciertos: float
    total_respuestas: int


class DashboardOut(BaseModel):
    id_estudiante: int
    nombre_estudiante: str | None = None
    racha_dias: int
    porcentaje_aciertos: float
    total_respuestas: int
    tarjetas_pendientes: int
    por_curso: list[CursoProgreso]


# ---- DTOs externos ----

class CredencialesAula(BaseModel):
    codigo: str
    password: str


class MaterialDescargado(BaseModel):
    """Lo que devuelve IScraper al modulo Academico."""
    curso_nombre: str
    ciclo: str | None = None
    turno: str | None = None
    tipo: str
    titulo: str
    url_archivo: str | None = None
    texto: str = ""


class PreguntaGenerada(BaseModel):
    """Lo que devuelve IIA al modulo Microestudio."""
    enunciado: str
    opciones: list[Opcion]
    explicacion: str = ""


class VideoGenerado(BaseModel):
    """Salida del adaptador PixVerse (uso futuro)."""
    task_id: str
    estado: str
    video_url: str | None = None
