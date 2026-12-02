import type { Dashboard } from "../types";

interface Props {
  dashboard: Dashboard | null;
  codigo: string;
  onIr: (vista: "filtro" | "material" | "cursos" | "microestudio" | "progreso") => void;
  onSimularBloqueo: () => void;
  onRefresh: () => void;
}

export default function DashboardScreen({ dashboard, codigo, onIr, onSimularBloqueo, onRefresh }: Props) {
  return (
    <section className="dashboard">
      <div className="saludo">
        <h2>Hola{dashboard?.nombre_estudiante ? `, ${dashboard.nombre_estudiante}` : ""}</h2>
        <p className="muted">Estudiante {codigo} · UNJBG</p>
      </div>

      <div className="tarjetas-grid">
        <div className="tarjeta stat">
          <strong>{dashboard?.racha_dias ?? 0}</strong>
          <span>dias de racha</span>
        </div>
        <div className="tarjeta stat">
          <strong>{dashboard?.porcentaje_aciertos ?? 0}%</strong>
          <span>efectividad</span>
        </div>
        <div className="tarjeta stat">
          <strong>{dashboard?.tarjetas_pendientes ?? 0}</strong>
          <span>tarjetas pendientes</span>
        </div>
      </div>

      <div className="tarjeta microestudio">
        <h3>Microaprendizaje del dia</h3>
        <p>
          Tienes <strong>{dashboard?.tarjetas_pendientes ?? 0}</strong> repasos pendientes.
          Sesiones cortas de 3-5 minutos con repeticion espaciada.
        </p>
        <button className="btn primario" onClick={() => onIr("microestudio")}>
          Iniciar sesion de estudio
        </button>
      </div>

      <div className="acciones">
        <button className="btn" onClick={() => onIr("filtro")}>Filtro de Distracciones</button>
        <button className="btn" onClick={() => onIr("material")}>Anadir Material</button>
        <button className="btn" onClick={() => onIr("cursos")}>Mis Cursos</button>
        <button className="btn" onClick={() => onIr("progreso")}>Mi Progreso</button>
        <button className="btn prueba" onClick={onSimularBloqueo}>
          Simular app bloqueada
        </button>
        <button className="btn tenue" onClick={onRefresh}>Actualizar</button>
      </div>
    </section>
  );
}
