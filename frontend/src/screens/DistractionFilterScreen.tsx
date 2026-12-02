import { useCallback, useEffect, useState } from "react";
import { api } from "../api/client";
import type { AppRestringida } from "../types";

// Catalogo de apps de entretenimiento configurables (RF-03).
// Las apps criticas (llamadas, mensajeria, emergencia) NO se listan: RF-04.
const CATALOGO: Omit<AppRestringida, "id" | "estado_bloqueo">[] = [
  { package_name: "com.zhiliaoapp.musically", nombre: "TikTok", categoria: "redes_sociales" },
  { package_name: "com.instagram.android", nombre: "Instagram", categoria: "redes_sociales" },
  { package_name: "com.facebook.katana", nombre: "Facebook", categoria: "redes_sociales" },
  { package_name: "com.twitter.android", nombre: "X (Twitter)", categoria: "redes_sociales" },
  { package_name: "com.google.android.youtube", nombre: "YouTube", categoria: "video" },
  { package_name: "com.netflix.mediaclient", nombre: "Netflix", categoria: "video" },
  { package_name: "com.king.candycrushsaga", nombre: "Candy Crush", categoria: "juegos" },
  { package_name: "com.supercell.clashofclans", nombre: "Clash of Clans", categoria: "juegos" },
];

export default function DistractionFilterScreen({ idEstudiante }: { idEstudiante: number }) {
  const [seleccionadas, setSeleccionadas] = useState<Set<string>>(new Set());
  const [guardado, setGuardado] = useState(false);
  const [pausado, setPausado] = useState(false);

  useEffect(() => {
    api
      .listarApps(idEstudiante)
      .then((apps) => setSeleccionadas(new Set(apps.filter((a) => a.estado_bloqueo).map((a) => a.package_name))))
      .catch(() => undefined);
  }, [idEstudiante]);

  const toggle = (pkg: string) => {
    setSeleccionadas((prev) => {
      const next = new Set(prev);
      if (next.has(pkg)) next.delete(pkg);
      else next.add(pkg);
      return next;
    });
    setGuardado(false);
  };

  const guardar = useCallback(async () => {
    const apps = CATALOGO.filter((c) => seleccionadas.has(c.package_name)).map((c) => ({
      ...c,
      estado_bloqueo: true,
    }));
    await api.guardarApps(idEstudiante, apps);
    setGuardado(true);
  }, [idEstudiante, seleccionadas]);

  return (
    <section>
      <h2>Filtro de Distracciones</h2>
      <p className="muted">
        Selecciona las apps de entretenimiento que activaran la interrupcion positiva (RF-03).
        Las apps de llamadas, mensajeria y emergencia nunca se bloquean (RF-04).
      </p>

      <div className="lista-apps">
        {CATALOGO.map((app) => (
          <label key={app.package_name} className="app-item">
            <div>
              <strong>{app.nombre}</strong>
              <span className="muted"> {app.categoria}</span>
            </div>
            <input
              type="checkbox"
              checked={seleccionadas.has(app.package_name)}
              onChange={() => toggle(app.package_name)}
            />
          </label>
        ))}
      </div>

      <div className="acciones">
        <button className="btn primario" onClick={guardar}>Guardar y Enfocarme</button>
        <button
          className="btn"
          onClick={() => {
            setPausado(!pausado);
            setTimeout(() => setPausado(false), 3600_000); // pausa de 1 hora (ADV_01 E3)
          }}
        >
          {pausado ? "Filtro en pausa (1h)" : "Pausar filtro (1 hora)"}
        </button>
      </div>
      {guardado && <p className="exito">Lista guardada. El filtro se aplicara en la app Android.</p>}
      {pausado && <p className="muted">Filtro desactivado temporalmente por 1 hora.</p>}
    </section>
  );
}
