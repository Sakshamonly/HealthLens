# HealthLens local backend

The local FastAPI backend accepts email/password accounts, verifies an HTTP-only session cookie, processes CBC report files through the AIML pipeline, and scopes saved reports and trends to the signed-in account.

## Local database and files

By default, accounts, password hashes, sessions, report metadata, and analyzed report JSON are stored in SQLite at `backend/data/healthlens.sqlite3`. The launcher sets this path explicitly. Passwords are stored as salted PBKDF2 hashes; the database is not encrypted at rest.

Original uploads and intermediate OCR/CSV files are held in temporary directories during processing. Successful analysis removes them. Failed analysis can retain a source file until the backend process stops. Do not use real patient reports.

## Run locally

From the workspace root, run:

```powershell
.\run-healthlens.ps1
```

The launcher asks whether to open Chrome, Brave, Edge, or the default browser, starts the API and Next.js frontend, waits for both services, and opens `http://localhost:3000`. Keep the two service windows open; stop each with Ctrl+C.

Manual commands if needed:

```powershell
cd B:\Healthlens\backend
$env:HEALTHLENS_AUTH_MODE = "local"
$env:HEALTHLENS_DB_PATH = "B:\Healthlens\backend\data\healthlens.sqlite3"
$env:HEALTHLENS_AIML_PATH = "B:\Healthlens\aiml"
$env:PYTHONPATH = "B:\Healthlens\backend;B:\Healthlens\aiml"
..\aiml\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

In another terminal:

```powershell
cd B:\Healthlens\frontend
$env:NEXT_PUBLIC_AUTH_MODE = "local"
$env:NEXT_PUBLIC_API_BASE_URL = "http://localhost:8000"
pnpm run dev
```

The API health endpoint is `http://localhost:8000/health`; OpenAPI documentation is at `http://localhost:8000/docs`.

## Analysis limitations

- CBC classification uses only recognized reference intervals printed on the report. If OCR cannot parse an interval, the status is unavailable rather than compared to a universal range.
- OCR and consistency checks can raise review flags, but cannot prove that a report is genuine or forged.
- Analysis is informational, not a diagnosis or substitute for clinical advice.

## Tests

From the workspace root in PowerShell:

```powershell
$env:PYTHONPATH = "B:\Healthlens\backend;B:\Healthlens\aiml"
& "B:\Healthlens\aiml\.venv\Scripts\python.exe" -m unittest discover -s backend\tests -v
```

Cloud deployment remains a separate configuration: the Supabase/Postgres mode requires provider credentials, an applied migration, and deployment-specific privacy/security review.
