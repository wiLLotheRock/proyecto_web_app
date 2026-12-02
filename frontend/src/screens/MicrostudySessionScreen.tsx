import { useEffect, useState } from "react";
import { api } from "../api/client";
import type { EvaluarResponse, Reto } from "../types";

interface Props {
  idEstudiante: number;
  onFinalizar: () => void;
}

export default function MicrostudySessionScreen({ idEstudiante, onFinalizar }: Props) {
  const [retos, setRetos] = useState<Reto[]>([]);
  const [idx, setIdx] = useState(0);
  const [seleccion, setSeleccion] = useState<number | null>(null);
  const [resultado, setResultado] = useState<EvaluarResponse | null>(null);
  const [aciertos, setAciertos] = useState(0);
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    api
      .retosCache(idEstudiante)
      .then(setRetos)
      .catch(() => setError("No se pudo cargar la cache de retos."))
      .finally(() => setCargando(false));
  }, [idEstudiante]);

  const responder = async () => {
    const reto = retos[idx];
    if (seleccion == null) return;
    try {
      const res = await api.evaluar(idEstudiante, reto.id, seleccion);
      setResultado(res);
      if (res.correcta) setAciertos((a) => a + 1);
    } catch {
      setError("Error al evaluar la respuesta.");
    }
  };

  const siguiente = () => {
    setResultado(null);
    setSeleccion(null);
    setIdx((i) => i + 1);
  };

  if (cargando) return <p className="vacio">Cargando sesion...</p>;
  if (error) return <p className="error">{error}</p>;
  if (retos.length === 0) {
    return (
      <section>
        <h2>Sesion de microaprendizaje</h2>
        <div className="tarjeta vacio">
          <p>No hay retos disponibles. Genera preguntas desde "Mis Cursos" primero.</p>
          <button className="btn" onClick={onFinalizar}>Volver</button>
        </div>
      </section>
    );
  }

  // Evaluacion final al completar las preguntas (ADV_07, E14)
  if (idx >= retos.length) {
    const pct = Math.round((100 * aciertos) / retos.length);
    return (
      <section className="evaluacion">
        <h2>Evaluacion de la sesion</h2>
        <div className="tarjeta stat grande">
          <strong>{pct}%</strong>
          <span>{aciertos} de {retos.length} correctas</span>
        </div>
        <p className="muted">
          Los conceptos fallados quedan programados para repaso prioritario (repeticion espaciada).
        </p>
        <button className="btn primario" onClick={onFinalizar}>Finalizar sesion</button>
      </section>
    );
  }

  const reto = retos[idx];

  return (
    <section className="quiz">
      <div className="quiz__head">
        <span>Pregunta {idx + 1} de {retos.length}</span>
        <div className="barra"><div className="barra__fill" style={{ width: `${(idx / retos.length) * 100}%` }} /></div>
      </div>
      <div className="tarjeta">
        <p className="enunciado">{reto.enunciado}</p>
        <div className="opciones-quiz">
          {reto.opciones.map((o, i) => {
            let clase = "opcion";
            if (resultado) {
              if (i === resultado.respuesta_correcta) clase += " correcta";
              else if (i === seleccion && !resultado.correcta) clase += " incorrecta";
            } else if (i === seleccion) clase += " seleccionada";
            return (
              <button
                key={i}
                className={clase}
                disabled={!!resultado}
                onClick={() => setSeleccion(i)}
              >
                {String.fromCharCode(65 + i)}. {o.texto}
              </button>
            );
          })}
        </div>

        {!resultado ? (
          <button className="btn primario" onClick={responder} disabled={seleccion == null}>
            Responder
          </button>
        ) : (
          <div className={`feedback ${resultado.correcta ? "ok" : "mal"}`}>
            <strong>{resultado.correcta ? "Correcto" : "Incorrecto"}</strong>
            {resultado.explicacion && <p>{resultado.explicacion}</p>}
            <p className="muted">Proximo repaso: {resultado.proximo_repaso}</p>
            <button className="btn primario" onClick={siguiente}>
              {idx + 1 >= retos.length ? "Ver evaluacion" : "Siguiente"}
            </button>
          </div>
        )}
      </div>
    </section>
  );
}
