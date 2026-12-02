export interface Curso {
  id: number;
  nombre: string;
  ciclo?: string | null;
  turno?: string | null;
  n_materiales: number;
  n_preguntas?: number;
}

export interface Material {
  id: number;
  id_curso: number;
  tipo: string;
  titulo: string;
  url_archivo?: string | null;
  texto_extraido?: string | null;
  fecha_subida?: string | null;
}

export interface Reto {
  id: number;
  id_curso?: number | null;
  tipo: string;
  enunciado: string;
  opciones: { texto: string; es_correcta?: boolean }[];
  proximo_repaso?: string | null;
}

export interface EvaluarResponse {
  correcta: boolean;
  respuesta_correcta: number;
  explicacion: string;
  proximo_repaso: string;
}

export interface AppRestringida {
  id: number;
  package_name: string;
  nombre: string;
  categoria?: string | null;
  estado_bloqueo: boolean;
}

export interface Dashboard {
  id_estudiante: number;
  nombre_estudiante?: string | null;
  racha_dias: number;
  porcentaje_aciertos: number;
  total_respuestas: number;
  tarjetas_pendientes: number;
  por_curso: { id_curso: number; nombre_curso?: string | null; porcentaje_aciertos: number; total_respuestas: number }[];
}

export interface ResultadoSincronizacion {
  id_estudiante: number;
  estado: string;
  cursos_nuevos: number;
  materiales_descargados: number;
  mensaje: string;
}
