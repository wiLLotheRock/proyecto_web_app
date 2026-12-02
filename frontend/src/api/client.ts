import type {
  AppRestringida,
  Curso,
  Dashboard,
  EvaluarResponse,
  Material,
  Reto,
  ResultadoSincronizacion,
} from "../types";

// En desarrollo el backend corre en la misma maquina o en otro equipo de la LAN.
// Si la app se abre desde otro dispositivo (celular via QR), se usa el mismo
// host con el puerto 8000 del backend. Se puede forzar con VITE_API_URL.
const defaultApi =
  window.location.hostname === "localhost" || window.location.hostname === "127.0.0.1"
    ? "http://localhost:8000"
    : `http://${window.location.hostname}:8000`;
const API_URL = import.meta.env.VITE_API_URL ?? defaultApi;

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const resp = await fetch(`${API_URL}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!resp.ok) {
    const detail = await resp.text();
    throw new Error(`API ${resp.status}: ${detail}`);
  }
  return resp.json() as Promise<T>;
}

const post = <T>(path: string, body: unknown) =>
  request<T>(path, { method: "POST", body: JSON.stringify(body) });

const put = <T>(path: string, body: unknown) =>
  request<T>(path, { method: "PUT", body: JSON.stringify(body) });

export const api = {
  // Academico
  sincronizar: (codigo: string, password: string) =>
    post<ResultadoSincronizacion>("/api/v1/academico/sincronizar", { codigo, password }),
  obtenerEstudiante: (codigo: string, nombre = "Estudiante") =>
    post<{ id: number; nombre: string; codigo_unjbg: string }>(
      `/api/v1/academico/estudiantes/${encodeURIComponent(codigo)}/obtener?nombre=${encodeURIComponent(nombre)}`,
      {},
    ),
  listarCursos: (idEstudiante: number) =>
    request<Curso[]>(`/api/v1/academico/estudiantes/${idEstudiante}/cursos`),
  listarMateriales: (idCurso: number) =>
    request<Material[]>(`/api/v1/academico/cursos/${idCurso}/materiales`),

  // Microestudio
  generarRetos: (idEstudiante: number, idCurso?: number, cantidad = 10) =>
    post<Reto[]>("/api/v1/microestudio/generar-retos", { id_estudiante: idEstudiante, id_curso: idCurso ?? null, cantidad }),
  retosCache: (idEstudiante: number) =>
    request<Reto[]>(`/api/v1/microestudio/retos-cache/${idEstudiante}`),
  evaluar: (idEstudiante: number, idReto: number, respuesta: number) =>
    post<EvaluarResponse>("/api/v1/microestudio/evaluar", { id_estudiante: idEstudiante, id_reto: idReto, respuesta }),
  listarApps: (idEstudiante: number) =>
    request<AppRestringida[]>(`/api/v1/microestudio/apps/${idEstudiante}`),
  guardarApps: (idEstudiante: number, apps: Omit<AppRestringida, "id">[]) =>
    put<AppRestringida[]>(`/api/v1/microestudio/apps/${idEstudiante}`, { id_estudiante: idEstudiante, apps }),

  // Gamificacion
  dashboard: (idEstudiante: number) =>
    request<Dashboard>(`/api/v1/gamificacion/dashboard/${idEstudiante}`),
};
