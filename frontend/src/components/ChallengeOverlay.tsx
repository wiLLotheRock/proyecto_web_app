import { useState } from "react";
import { api } from "../api/client";
import type { EvaluarResponse, Reto } from "../types";

interface Props {
  reto: Reto;
  idEstudiante: number;
  appNombre: string;
  onCerrar: () => void;
}

// ADV_05/06: overlay de interrupcion positiva. En Android esta pantalla la
// superpone el servicio nativo sobre la app bloqueada; aqui es un modal.
// Regla: no se puede cerrar sin responder (RF-05).
export default function ChallengeOverlay({ reto, idEstudiante, appNombre, onCerrar }: Props) {
  const [seleccion, setSeleccion] = useState<number | null>(null);
  const [resultado, setResultado] = useState<EvaluarResponse | null>(null);
  const [error, setError] = useState("");

  const responder = async () => {
    if (seleccion == null) return;
    try {
      setResultado(await api.evaluar(idEstudiante, reto.id, seleccion));
    } catch {
      setError("No se pudo evaluar la respuesta.");
    }
  };

  return (
    <div className="overlay-fondo">
      <div className="overlay reto-overlay">
        <div className="reto-overlay__head">
          <span className="badge">{appNombre}</span>
          <span className="muted">Interrupcion positiva</span>
        </div>
        <h3>Antes de continuar, responde:</h3>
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
                disabled={!!resultado || !!error}
                onClick={() => setSeleccion(i)}
              >
                {String.fromCharCode(65 + i)}. {o.texto}
              </button>
            );
          })}
        </div>

        {error && <p className="error">{error}</p>}

        {!resultado ? (
          <button className="btn primario grande" onClick={responder} disabled={seleccion == null}>
            Responder
          </button>
        ) : (
          <div className={`feedback ${resultado.correcta ? "ok" : "mal"}`}>
            <strong>{resultado.correcta ? "Correcto, acceso otorgado" : "Incorrecto"}</strong>
            {resultado.explicacion && <p>{resultado.explicacion}</p>}
            <button className="btn primario grande" onClick={onCerrar}>
              {resultado.correcta ? "Continuar" : "Entendido"}
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
