"""Adaptador IScraper: extraccion de material del Aula Virtual UNJBG.

Patron Adapter (RNF-MNT-01): si la web de la universidad cambia, solo se
modifica este archivo. Mientras no haya credenciales/endpoints reales
configurados, opera en "modo demo" devolviendo material de ejemplo para
poder desarrollar y probar el resto del sistema.
"""
import logging
import re

import httpx

from app.config import get_settings
from app.shared.contracts import CredencialesAula, MaterialDescargado

logger = logging.getLogger(__name__)

TEXTOS_DEMO = {
    "silabo": (
        "Sílabo del curso. El curso desarrolla los fundamentos de {tema}. "
        "Unidad 1: Introducción y conceptos básicos. "
        "Unidad 2: Análisis de {tema} y sus aplicaciones. "
        "Unidad 3: Diseño, implementación y evaluación. "
        "Criterios de evaluación: dos exámenes parciales (40%), trabajos (30%), "
        "proyecto final (30%). Bibliografía: textos especializados y artículos "
        "científicos recientes sobre {tema}."
    ),
    "presentacion": (
        "Diapositivas de clase. Concepto clave: {tema} se define como el "
        "conjunto de principios, métodos y técnicas orientados a resolver "
        "problemas complejos de forma sistemática. Los estudiantes deben "
        "comprender las etapas del proceso: análisis de requisitos, diseño de "
        "la solución, implementación y verificación. Ejemplos aplicados en "
        "contextos reales de la industria."
    ),
    "guia": (
        "Guía de laboratorio. Objetivo: aplicar los conceptos teóricos de "
        "{tema} en un entorno práctico. Materiales: equipo de cómputo, "
        "entorno de desarrollo, datasets de práctica. Procedimiento: 1) revisar "
        "la documentación, 2) implementar la solución propuesta, 3) ejecutar "
        "las pruebas y registrar resultados, 4) documentar conclusiones. "
        "Rúbrica de evaluación: cumplimiento de objetivos (50%), calidad del "
        "código (30%), informe (20%)."
    ),
    "pdf": (
        "Documento PDF del curso. Este material profundiza en {tema} abordando "
        "su marco teórico, casos de estudio y ejercicios propuestos. Temas "
        "tratados: fundamentos, modelos y algoritmos, buenas prácticas, errores "
        "comunes y soluciones. Incluye bibliografía comentada y preguntas de "
        "autoevaluación al final de cada capítulo."
    ),
}

CURSOS_DEMO = [
    {"nombre": "Ingeniería Web", "ciclo": "2025-I", "turno": "Noche"},
    {"nombre": "Base de Datos", "ciclo": "2025-I", "turno": "Mañana"},
    {"nombre": "Programación II", "ciclo": "2025-I", "turno": "Tarde"},
]

TEMAS_POR_CURSO = {
    "Ingeniería Web": "arquitectura cliente-servidor y APIs REST",
    "Base de Datos": "modelado relacional y normalización",
    "Programación II": "programación orientada a objetos",
}


class AulaVirtualScraper:
    """Implementacion de IScraper contra el Aula Virtual UNJBG."""

    def __init__(self):
        self._settings = get_settings()

    @property
    def _configurado(self) -> bool:
        return bool(self._settings.unjbg_base_url and self._settings.unjbg_login_url)

    def descargar_material(self, credenciales: CredencialesAula) -> list[MaterialDescargado]:
        if not self._configurado:
            logger.info("Aula Virtual no configurada; usando datos de demostracion")
            return self._demo_material()
        return self._descargar_real(credenciales)

    # ---- Integracion real (pendiente de endpoints del Aula Virtual) ----

    def _descargar_real(self, credenciales: CredencialesAula) -> list[MaterialDescargado]:
        """TODO: autenticar en UNJBG y parsear el listado de cursos/materiales.

        Esqueleto httpx listo para completar cuando se conozcan las URLs y el
        formato del Aula Virtual. Debe devolver MaterialDescargado normalizados.
        """
        with httpx.Client(timeout=30.0, follow_redirects=True) as client:
            # 1. Login (formulario o AJAX) - ajustar campos segun el portal real
            resp = client.post(
                self._settings.unjbg_login_url,
                data={"usuario": credenciales.codigo, "clave": credenciales.password},
            )
            resp.raise_for_status()
            # 2. Listar cursos del semestre actual
            # 3. Por cada curso, descargar silabos/PDFs y extraer texto
            #    (pypdf para PDF, BeautifulSoup para HTML)
            raise NotImplementedError(
                "Integracion real con el Aula Virtual UNJBG pendiente de definir endpoints"
            )

    # ---- Modo demostracion ----

    def _demo_material(self) -> list[MaterialDescargado]:
        items: list[MaterialDescargado] = []
        for curso in CURSOS_DEMO:
            tema = TEMAS_POR_CURSO.get(curso["nombre"], "los contenidos del curso")
            for tipo in ("silabo", "presentacion", "guia", "pdf"):
                plantilla = TEXTOS_DEMO[tipo]
                # Repetir bloques para superar el minimo de texto que exige la IA
                cuerpo = plantilla.format(tema=tema)
                texto = "\n\n".join(cuerpo for _ in range(3))
                items.append(MaterialDescargado(
                    curso_nombre=curso["nombre"],
                    ciclo=curso["ciclo"],
                    turno=curso["turno"],
                    tipo=tipo,
                    titulo=f"{curso['nombre']} - {tipo.capitalize()}",
                    url_archivo=None,
                    texto=texto,
                ))
        return items


_scraper: AulaVirtualScraper | None = None


def get_scraper() -> AulaVirtualScraper:
    global _scraper
    if _scraper is None:
        _scraper = AulaVirtualScraper()
    return _scraper
