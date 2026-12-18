# CandidateSense AI

CandidateSense AI is a human-reviewed interview intelligence and explainable
skill-assessment project. It is intended to help compare resume and job-related
evidence, support structured interviews, and present understandable assessment
results.

The project will not infer personality, honesty, emotion, or suitability from
voice or appearance, and it will not make automatic hiring decisions. Assessment
evidence should be job-related, explainable, and available for human review.

## Roadmap

1. **Project foundation** — create the backend and frontend workspaces.
   *(Complete)*
2. **Backend foundation** — add versioned health and candidate endpoints with
   Pydantic validation and Pytest coverage. *(Current phase)*
3. **Web application foundation** — build a React and TypeScript interface.
4. **Resume and job description analysis** — accept a resume PDF and job
   description, extract skills, and show semantic matches and gaps.
5. **Interview support** — generate job-related questions and accept interview
   audio for transcription.
6. **Explainable assessment** — evaluate answers against a clear rubric and
   produce an evidence-based report for human review.
7. **Persistence and delivery** — add MongoDB and Docker-based
   development and deployment workflows.

## Proposed structure

```text
CandidateSense AI/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   └── schemas.py
│   ├── tests/
│   │   ├── test_main.py
│   │   └── test_candidates.py
│   ├── .env.example
│   └── requirements.txt
├── frontend/                 # Reserved for the later React phase
├── .gitignore
└── README.md
```

## Backend quick start

From the project root in PowerShell:

```powershell
cd "D:\CandidateSense AI\backend"
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`. In a second PowerShell
window, verify the health check:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/api/v1/health | ConvertTo-Json
```

The response includes the health status, project name, and a short message.
You can also open `http://127.0.0.1:8000/docs` to try the endpoint in Swagger UI.
The original `/health` route remains available as a compatibility alias.

The `POST /api/v1/candidates` endpoint validates candidate name, email, job
role, and non-negative experience. Valid profiles receive a structured response;
the endpoint does not save candidate data. Invalid request data receives
FastAPI's standard HTTP 422 validation response.

This backend does not yet load `.env` values or connect to AI services or a
database.
