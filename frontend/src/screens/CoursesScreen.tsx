import { useCallback, useEffect, useState } from "react";
import { api } from "../api/client";
import type { Curso, Material, Reto } from "../types";

export default function CoursesScreen({ idEstudiante }: { idEstudiante: number }) {
  const [cursos, setCursos] = useState<Curso[]>([]);
  const [cursoSel, setCursoSel] = useState<Curso | null>(null);
  const [materiales, setMateriales] = useState<Material[]>([]);
  const [retos, setRetos] = useState<Reto[]>([]);
  const [cargando, setCargando] = useState(false);
  const [mensaje, setMensaje] = useState("");

  const cargarCursos = useCallback(async () => {
    try {
      setCursos(await api.listarCursos(idEstudiante));
    } catch {
      setCursos([]);
    }
  }, [idEstudiante]);

  useEffect(() => {
    cargarCursos();
  }, [cargarCursos]);

  const abrirCurso = async (curso: Curso) => {
    setCursoSel(curso);
    setRetos([]);
    setMensaje("");
    try {
      setMateriales(await api.listarMateriales(curso.id));
    } catch {
      setMateriales([]);
    }
  };

  const generar = async () => {
    if (!cursoSel) return;
    setCargando(true);
    setMensaje("Generando preguntas con IA...");
    try {
      const nuevos = await api.generarRetos(idEstudiante, cursoSel.id, 10);
      setRetos((prev) => [...prev, ...nuevos]);
      setMensaje(nuevos.length ? `${nuevos.length} preguntas generadas.` : "No se generaron preguntas (material insuficiente).");
    } catch (err) {
      setMensaje(err instanceof Error ? err.message : "Error al generar preguntas.");
    } finally {
      setCargando(false);
    }
  };

  if (cursoSel) {
    return (
      <section>
        <button className="btn tenue" onClick={() => setCursoSel(null)}>← Mis Cursos</button>
        <h2>{cursoSel.nombre}</h2>
        <p className="muted">
          {cursoSel.ciclo} · {cursoSel.turno} · {cursoSel.n_materiales} recursos extraidos
        </p>

        <h3>Materiales</h3>
        {materiales.length === 0 && <p className="vacio">Sin materiales en este curso.</p>}
        <ul className="lista">
          {materiales.map((m) => (
            <li key={m.id} className="tarjeta">
              <strong>{m.titulo}</strong>
              <span className="badge">{m.tipo}</span>
            </li>
          ))}
        </ul>

        <h3>Banco de preguntas ({retos.length})</h3>
        <button className="btn primario" onClick={generar} disabled={cargando}>
          {cargando ? "Generando..." : "Generar preguntas con IA"}
        </button>
        {mensaje && <p className="muted">{mensaje}</p>}
        <ul className="lista">
          {retos.map((r) => (
            <li key={r.id} className="tarjeta">
              <p>{r.enunciado}</p>
              <ol className="opciones">
                {r.opciones.map((o, i) => (
                  <li key={i}>{o.texto}</li>
                ))}
              </ol>
            </li>
          ))}
        </ul>
      </section>
    );
  }

  return (
    <section>
      <h2>Mis Cursos</h2>
      <p className="muted">Cursos matriculados del semestre actual (ADV_04).</p>
      {cursos.length === 0 && (
        <div className="tarjeta vacio">
          <p>No hay cursos sincronizados. Ve a "Anadir Material" para conectar el Aula Virtual.</p>
        </div>
      )}
      <ul className="lista">
        {cursos.map((c) => (
          <li key={c.id}>
            <button className="curso-card" onClick={() => abrirCurso(c)}>
              <strong>{c.nombre}</strong>
              <span className="muted">{c.ciclo} · {c.turno}</span>
              <span className="badge">{c.n_materiales} recursos</span>
            </button>
          </li>
        ))}
      </ul>
    </section>
  );
}
