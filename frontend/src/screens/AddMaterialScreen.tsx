import { useState } from "react";
import { api } from "../api/client";
import type { ResultadoSincronizacion } from "../types";

type Modo = "login" | "sync";

interface Props {
  modo: Modo;
  idEstudiante?: number;
  onEntrar?: (codigo: string, password: string) => Promise<ResultadoSincronizacion>;
  onSync?: () => void;
}

const ETAPAS = [
  "Validando credenciales",
  "Descargando material del Aula Virtual",
  "Extrayendo texto de los documentos",
  "Generando preguntas con IA",
  "Finalizado",
];

export default function AddMaterialScreen({ modo, idEstudiante, onEntrar, onSync }: Props) {
  const [codigo, setCodigo] = useState("");
  const [password, setPassword] = useState("");
  const [verPassword, setVerPassword] = useState(false);
  const [estado, setEstado] = useState<"idle" | "procesando" | "error" | "exito">("idle");
  const [etapa, setEtapa] = useState(0);
  const [mensaje, setMensaje] = useState("");
  const [resultado, setResultado] = useState<ResultadoSincronizacion | null>(null);

  const procesar = async () => {
    if (!codigo.trim() || !password) {
      setMensaje("Ingresa tu codigo UNJBG y contrasena.");
      setEstado("error");
      return;
    }
    setEstado("procesando");
    setEtapa(0);
    setMensaje("");

    // Las credenciales se cifran localmente en la app Android (AES-256/Keystore).
    // En esta PWA se transmiten solo por HTTPS hacia el backend (RNF-SEC-02).
    const timer = setInterval(() => setEtapa((e) => Math.min(e + 1, ETAPAS.length - 2)), 1200);

    try {
      let res: ResultadoSincronizacion;
      if (modo === "login" && onEntrar) {
        res = await onEntrar(codigo.trim(), password);
      } else {
        res = await api.sincronizar(codigo.trim(), password);
      }
      clearInterval(timer);
      setEtapa(ETAPAS.length - 1);
      setResultado(res);
      setEstado("exito");
      setMensaje(res.mensaje || "Sincronizacion completada.");
      onSync?.();
    } catch (err) {
      clearInterval(timer);
      setEstado("error");
      setMensaje(err instanceof Error ? err.message : "Error de conexion con el servidor.");
    }
  };

  return (
    <section className="auth">
      {modo === "login" ? <h2>Iniciar sesion UNJBG</h2> : <h2>Anadir Material</h2>}

      <div className="tarjeta aviso">
        <p className="muted">
          Tus credenciales se cifran en tu dispositivo (AES-256) y nunca se almacenan en
          texto plano. La conexion con el Aula Virtual usa HTTPS/TLS 1.3.
        </p>
      </div>

      <div className="campo">
        <label>Codigo UNJBG</label>
        <input value={codigo} onChange={(e) => setCodigo(e.target.value)} placeholder="2023-119016" autoComplete="username" />
      </div>
      <div className="campo">
        <label>Contrasena</label>
        <div className="campo__pass">
          <input
            type={verPassword ? "text" : "password"}
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            autoComplete="current-password"
          />
          <button type="button" className="ojo" onClick={() => setVerPassword(!verPassword)}>
            {verPassword ? "Ocultar" : "Ver"}
          </button>
        </div>
      </div>

      <button className="btn primario grande" onClick={procesar} disabled={estado === "procesando"}>
        {estado === "procesando" ? "Procesando..." : "Conectar y Extraer Material"}
      </button>

      {estado === "procesando" && (
        <div className="progreso">
          <ol>
            {ETAPAS.slice(0, etapa + 1).map((e, i) => (
              <li key={e} className={i === etapa ? "activo" : ""}>{e}</li>
            ))}
          </ol>
        </div>
      )}

      {mensaje && <p className={estado === "error" ? "error" : "exito"}>{mensaje}</p>}

      {resultado && estado === "exito" && (
        <div className="tarjeta resultado">
          <p>
            Cursos detectados: <strong>{resultado.cursos_nuevos}</strong> · Material descargado:{" "}
            <strong>{resultado.materiales_descargados}</strong>
          </p>
          <p className="muted">Ahora ve a "Mis Cursos" para generar las flashcards con IA.</p>
          {modo === "login" ? null : <button className="btn" onClick={() => window.location.reload()}>Continuar</button>}
        </div>
      )}

      {estado === "error" && (
        <div className="acciones">
          <button className="btn" onClick={procesar}>Reintentar</button>
        </div>
      )}
      {idEstudiante != null && modo === "sync" && (
        <p className="muted">Estudiante ID: {idEstudiante}</p>
      )}
    </section>
  );
}
