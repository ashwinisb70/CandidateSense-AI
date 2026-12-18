# CandidateSense AI

CandidateSense AI is a human-reviewed interview intelligence and explainable
skill-assessment project. It is intended to help compare resume and job-related
evidence, support structured interviews, and present understandable assessment
results.

The project will not infer personality, honesty, emotion, or suitability from
voice or appearance, and it will not make automatic hiring decisions. Assessment
evidence should be job-related, explainable, and available for human review.

## Roadmap

1. **Project foundation** — create the backend and frontend workspaces and a
   FastAPI health check. *(Current phase)*
2. **Web application foundation** — build a React and TypeScript interface.
3. **Resume and job description analysis** — accept a resume PDF and job
   description, extract skills, and show semantic matches and gaps.
4. **Interview support** — generate job-related questions and accept interview
   audio for transcription.
5. **Explainable assessment** — evaluate answers against a clear rubric and
   produce an evidence-based report for human review.
6. **Persistence and delivery** — add MongoDB, automated tests, and Docker-based
   development and deployment workflows.

## Proposed structure

```text
CandidateSense AI/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   └── main.py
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
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`. In a second PowerShell
window, verify the health check:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
```

The expected response is:

```text
status
------
ok
```

This initial backend does not yet load `.env` values or connect to AI services
or a database.
