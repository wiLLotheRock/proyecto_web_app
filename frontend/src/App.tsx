import { useCallback, useEffect, useState } from "react";
import { api } from "./api/client";
import type { Dashboard, Reto } from "./types";
import AddMaterialScreen from "./screens/AddMaterialScreen";
import CoursesScreen from "./screens/CoursesScreen";
import DashboardScreen from "./screens/DashboardScreen";
import DistractionFilterScreen from "./screens/DistractionFilterScreen";
import MicrostudySessionScreen from "./screens/MicrostudySessionScreen";
import ChallengeOverlay from "./components/ChallengeOverlay";

type Vista =
  | "dashboard"
  | "filtro"
  | "material"
  | "cursos"
  | "microestudio"
  | "progreso";

export default function App() {
  const [vista, setVista] = useState<Vista>("dashboard");
  const [idEstudiante, setIdEstudiante] = useState<number | null>(() => {
    const v = localStorage.getItem("studylock_id_estudiante");
    return v ? Number(v) : null;
  });
  const [codigo, setCodigo] = useState<string>(() => localStorage.getItem("studylock_codigo") ?? "");
  const [dashboard, setDashboard] = useState<Dashboard | null>(null);
  const [retoOverlay, setRetoOverlay] = useState<Reto | null>(null);
  const [overlayAbierto, setOverlayAbierto] = useState(false);

  const refrescarDashboard = useCallback(async () => {
    if (idEstudiante == null) return;
    try {
      setDashboard(await api.dashboard(idEstudiante));
    } catch {
      setDashboard(null);
    }
  }, [idEstudiante]);

  useEffect(() => {
    refrescarDashboard();
  }, [refrescarDashboard]);

  const entrar = async (cod: string, pass: string) => {
    // 1) sincroniza material del Aula Virtual
    const sync = await api.sincronizar(cod, pass);
    const id = sync.id_estudiante;
    setIdEstudiante(id);
    setCodigo(cod);
    localStorage.setItem("studylock_id_estudiante", String(id));
    localStorage.setItem("studylock_codigo", cod);
    await refrescarDashboard();
    return sync;
  };

  const cerrarSesion = () => {
    localStorage.removeItem("studylock_id_estudiante");
    localStorage.removeItem("studylock_codigo");
    setIdEstudiante(null);
    setDashboard(null);
    setVista("dashboard");
  };

  // Simulacion de "interrupcion positiva": en Android lo dispara el servicio
  // nativo al detectar una app restringida; aqui es un boton de prueba.
  const simularBloqueo = async () => {
    if (idEstudiante == null) return;
    try {
      const retos = await api.retosCache(idEstudiante);
      if (retos.length > 0) {
        setRetoOverlay(retos[Math.floor(Math.random() * Math.min(retos.length, 2))]);
        setOverlayAbierto(true);
      } else {
        alert("No hay retos en cache. Genera preguntas primero desde Mis Cursos.");
      }
    } catch {
      alert("No se pudo cargar la cache de retos.");
    }
  };

  if (idEstudiante == null) {
    return <AddMaterialScreen modo="login" onEntrar={entrar} />;
  }

  return (
    <div className="app">
      <header className="topbar">
        <h1>StudyLock <span>UNJBG</span></h1>
        <button className="link" onClick={cerrarSesion}>Salir</button>
      </header>

      <main className="contenido">
        {vista === "dashboard" && (
          <DashboardScreen
            dashboard={dashboard}
            codigo={codigo}
            onIr={setVista}
            onSimularBloqueo={simularBloqueo}
            onRefresh={refrescarDashboard}
          />
        )}
        {vista === "filtro" && <DistractionFilterScreen idEstudiante={idEstudiante} />}
        {vista === "material" && (
          <AddMaterialScreen modo="sync" idEstudiante={idEstudiante} onSync={() => refrescarDashboard()} />
        )}
        {vista === "cursos" && <CoursesScreen idEstudiante={idEstudiante} />}
        {vista === "microestudio" && (
          <MicrostudySessionScreen
            idEstudiante={idEstudiante}
            onFinalizar={() => {
              refrescarDashboard();
              setVista("dashboard");
            }}
          />
        )}
        {vista === "progreso" && <ProgresoScreen dashboard={dashboard} />}
      </main>

      {overlayAbierto && retoOverlay && (
        <ChallengeOverlay
          reto={retoOverlay}
          idEstudiante={idEstudiante}
          appNombre="TikTok"
          onCerrar={() => {
            setOverlayAbierto(false);
            setRetoOverlay(null);
            refrescarDashboard();
          }}
        />
      )}
    </div>
  );
}

function ProgresoScreen({ dashboard }: { dashboard: Dashboard | null }) {
  if (!dashboard) return <p className="vacio">Sin datos de progreso todavia.</p>;
  return (
    <section>
      <h2>Tu progreso</h2>
      <div className="tarjetas-grid">
        <div className="tarjeta stat">
          <strong>{dashboard.racha_dias}</strong>
          <span>dias de racha</span>
        </div>
        <div className="tarjeta stat">
          <strong>{dashboard.porcentaje_aciertos}%</strong>
          <span>efectividad</span>
        </div>
        <div className="tarjeta stat">
          <strong>{dashboard.total_respuestas}</strong>
          <span>respuestas</span>
        </div>
      </div>
      <h3>Por curso</h3>
      {dashboard.por_curso.length === 0 && <p className="vacio">Aun no hay datos por curso.</p>}
      {dashboard.por_curso.map((c) => (
        <div key={c.id_curso} className="curso-progreso">
          <div className="curso-progreso__head">
            <span>{c.nombre_curso ?? `Curso #${c.id_curso}`}</span>
            <strong>{c.porcentaje_aciertos}%</strong>
          </div>
          <div className="barra">
            <div className="barra__fill" style={{ width: `${c.porcentaje_aciertos}%` }} />
          </div>
        </div>
      ))}
    </section>
  );
}
