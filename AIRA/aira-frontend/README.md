# AIRA Frontend

React + TypeScript + Vite frontend for the existing AIRA FastAPI backend.

## Features
- JWT login using the existing OAuth2 password form endpoint.
- Incident lookup by ID (the backend currently has no incident-list endpoint).
- Incident summary, application logs, deployment records and service-health snapshots.
- ADMIN/SRE investigation action, with a waiting state while the current synchronous API runs.
- Structured report view: probable root cause, confidence, observed conditions, evidence references, evidence gaps and diagnostic recommendations.
- Investigation history and retrieval of saved reports.
- Responsive desktop and mobile layout.

## Requirements
- Node.js 18+ (Node 20 LTS recommended)
- npm
- AIRA backend running at `http://127.0.0.1:8000`

## Run on Windows PowerShell
1. Extract the ZIP.
2. Open PowerShell in the extracted `aira-frontend` folder.
3. Install packages:

   ```powershell
   npm install
   ```

4. Start the backend in a separate terminal from your existing `backend` directory:

   ```powershell
   .\.venv313\Scripts\Activate.ps1
   $env:OPENBLAS_NUM_THREADS="1"
   $env:OMP_NUM_THREADS="1"
   $env:MKL_NUM_THREADS="1"
   $env:NUMEXPR_NUM_THREADS="1"
   python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
   ```

5. Start the frontend:

   ```powershell
   npm run dev
   ```

6. Browse to `http://127.0.0.1:5173` and sign in using an existing AIRA username/password. The frontend does not create users.

## API routing
The Vite development server proxies `/api/*` and `/health` to `http://127.0.0.1:8000`, so local development does not require a FastAPI CORS change.

To use a different backend origin, copy `.env.example` to `.env` and set `VITE_API_BASE_URL`. If using a separate origin, configure FastAPI CORS for the frontend origin. Never put database credentials or the JWT signing secret in frontend environment variables.

## Build

```powershell
npm run build
npm run preview
```

The static production build is created in `dist/`. In production, route `/api` and `/health` to FastAPI through the same origin/reverse proxy, or configure `VITE_API_BASE_URL` and backend CORS.

## Backend endpoints consumed
- `POST /api/v1/auth/token` (form: `username`, `password`)
- `GET /health`
- `GET /api/v1/incidents/{incident_id}`
- `GET /api/v1/incidents/{incident_id}/logs`
- `GET /api/v1/incidents/{incident_id}/deployments`
- `GET /api/v1/incidents/{incident_id}/health`
- `GET /api/v1/incidents/{incident_id}/investigations`
- `POST /api/v1/investigations` (JSON: `incident_id`, `mode`)
- `GET /api/v1/investigations/{investigation_id}`

## Notes
- The investigation endpoint is synchronous today; the UI displays an indeterminate progress animation, not a fabricated percentage.
- Role information is read from the JWT only to decide whether to display the investigation button. Backend role checks remain authoritative.
- The UI does not perform remediation or modify operational systems.
