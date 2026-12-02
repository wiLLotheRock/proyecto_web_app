# StudyLock UNJBG 📚⏱️

Aplicación web (PWA) de estudio adaptativo, microaprendizaje e interrupción positiva, diseñada para los estudiantes de la Universidad Nacional Jorge Basadre Grohmann (UNJBG).

## 🚀 Stack Tecnológico

* **Frontend:** React + TypeScript + Vite, empaquetado como **PWA** (Progressive Web App). Se instala en el celular desde el navegador ("Agregar a pantalla de inicio") y puede migrarse a APK/AAB con Capacitor en una fase posterior.
* **Backend:** Python (FastAPI) — **Monolito Modular** con dominios `academico`, `microestudio` y `gamificacion`, siguiendo Arquitectura Hexagonal (puertos y adaptadores) y DDD.
* **Base de Datos:** MySQL en producción (`database/init.sql`); SQLite en desarrollo para pruebas rápidas.
* **ORM:** SQLAlchemy.
* **Integraciones externas:** adaptador `IScraper` (Aula Virtual UNJBG), adaptador `IIA` (API compatible con OpenAI) y adaptador **PixVerse** (`pixverse_client.py`) preparado para la generación de video con IA.

## 📂 Estructura del repositorio

```text
proyecto_web_app/
├── frontend/                  # PWA (React + Vite + TS)
│   └── src/
│       ├── api/client.ts      # Cliente HTTP hacia la API FastAPI
│       ├── screens/           # Dashboard, Filtro de Distracciones, Añadir
│       │                      # Material, Cursos, Sesión de Microestudio
│       └── components/        # ChallengeOverlay (interrupción positiva)
│
├── backend/                   # Monolito modular (FastAPI)
│   ├── app/
│   │   ├── config.py          # Settings (DATABASE_URL, API keys)
│   │   ├── database.py        # Engine y sesión SQLAlchemy
│   │   ├── shared/contracts.py# DTOs compartidos entre módulos
│   │   ├── modules/
│   │   │   ├── academico/     # Estudiante, Curso, Material + IScraper (RF-01)
│   │   │   ├── microestudio/  # Retos, Apps restringidas, respuestas,
│   │   │   │                  # repetición espaciada (RF-02 a RF-07)
│   │   │   └── gamificacion/  # Racha, efectividad, progreso por curso (RF-08)
│   │   └── infrastructure/external/
│   │       ├── scraper_unjbg.py  # Adaptador IScraper (modo demo si no hay config)
│   │       ├── ia_client.py      # Adaptador IIA (OpenAI-compatible / demo)
│   │       └── pixverse_client.py# Adaptador PixVerse (integración futura)
│   ├── requirements.txt
│   └── .env.example
│
└── database/init.sql          # Esquema MySQL: cada módulo es dueño de sus tablas
```

## ⚙️ Ejecución local

### 1. Backend (FastAPI)

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Windows (en Linux: source venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env         # ajustar valores
uvicorn app.main:app --reload --port 8000
```

Sin `DATABASE_URL` usa SQLite (`studylock.db`). Para MySQL:

```env
DATABASE_URL=mysql+pymysql://usuario:clave@localhost:3306/studylock_db
```

y ejecuta `database/init.sql` en MySQL (`pip install pymysql`).

### 2. Frontend (PWA)

```bash
cd frontend
npm install
npm run dev
```

Abre http://localhost:5173 en el PC, o **http://TU-IP-LOCAL:5173 en el celular**
(mismo WiFi) y usa "Agregar a pantalla de inicio" para instalarla como app.

### 3. Probar desde el celular (QR)

1. Levanta ambos servicios (backend en :8000, frontend en :5173 con `--host`).
2. Genera un QR con la URL `http://<IP-LOCAL>:5173` (cualquier generador QR).
3. Escanéalo con el celular, abre la PWA y agrégala a inicio.
4. El frontend detecta automáticamente el host y llama al backend en `:8000`.
   Permite el acceso en el Firewall de Windows a los puertos 5173 y 8000.

## 🔌 Integraciones pendientes

* **Aula Virtual UNJBG:** configura `UNJBG_BASE_URL` y `UNJBG_LOGIN_URL` en `backend/.env`
  y completa `_descargar_real()` en `scraper_unjbg.py`. Sin configuración, el sistema
  opera en **modo demo** con material de ejemplo.
* **IA:** configura `OPENAI_API_KEY`/`OPENAI_BASE_URL`/`IA_MODEL` para generación real de
  preguntas. Sin key, `ia_client.py` genera preguntas locales en modo demo.
* **PixVerse:** `PIXVERSE_API_KEY` y `PIXVERSE_BASE_URL` en `.env`; usa
  `get_pixverse_client().generar_video(prompt)` / `.consultar_estado(task_id)`.
