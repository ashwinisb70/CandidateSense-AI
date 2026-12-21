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
   Pydantic validation, MongoDB persistence, and Pytest coverage. *(Complete)*
3. **Resume upload and text extraction** — accept a resume PDF and extract
   text for an existing candidate. *(Complete)*
4. **Web application foundation** — build a React and TypeScript interface.
5. **Resume and job description analysis** — extract skills and show
   semantic matches and gaps.
6. **Interview support** — generate job-related questions and accept interview
   audio for transcription.
7. **Explainable assessment** — evaluate answers against a clear rubric and
   produce an evidence-based report for human review.
8. **Persistence and delivery** — add Docker-based
   development and deployment workflows.

## Proposed structure

```text
CandidateSense AI/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── database.py
│   │   ├── main.py
│   │   └── schemas.py
│   ├── tests/
│   │   ├── test_main.py
│   │   ├── test_candidates.py
│   │   └── test_resume.py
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
role, and non-negative experience. Valid profiles are saved to MongoDB and
receive a structured response with the inserted candidate ID. Invalid request
data receives FastAPI's standard HTTP 422 validation response.

The backend loads MongoDB settings from `backend/.env`. Keep this file private;
use `backend/.env.example` only as a template with placeholder values.

## Resume PDF upload and text extraction

The resume endpoint for a candidate that already exists in MongoDB is:

```text
POST /api/v1/candidates/{candidate_id}/resume
```

It accepts one PDF in a `multipart/form-data` request. In a multipart request,
the file is sent as a named form field rather than as JSON.

Required form field:

| Field | Type | Description |
| --- | --- | --- |
| `resume` | PDF file | The candidate resume to process |

### Validation and processing

- The filename must have a `.pdf` extension.
- The PDF is checked for its PDF signature as well as being parseable.
- The maximum upload size is 5 MB.
- Empty files are rejected.
- Malformed PDFs are rejected safely.
- PDFs with no extractable text are rejected.
- The candidate MongoDB ID must be valid and the candidate must already exist.
- Text-based PDFs can usually be extracted by PyMuPDF.
- Scanned/image-only PDFs may contain no extractable text. OCR is not included
  in Day 5.

PyMuPDF (`pymupdf`) opens the in-memory PDF bytes and reads text from the PDF
pages. The uploaded PDF is not permanently saved to the project directory or
stored as raw binary data in MongoDB.

For a valid request, the existing candidate document is updated with:

- `resume_filename`
- `resume_text`
- `resume_character_count`
- `resume_uploaded_at` (UTC timestamp)

The update uses the requested candidate ID only and does not create a duplicate
candidate.

### Successful response

```json
{
  "status": "success",
  "message": "Resume uploaded and processed successfully.",
  "candidate_id": "68e...",
  "filename": "resume.pdf",
  "extracted_text": "Resume content...",
  "character_count": 1200
}
```

The actual `character_count` is the number of characters in extracted text.
The `candidate_id` in the response is the supplied MongoDB ID string.

Common errors include `400` for invalid or malformed PDF input, `413` for a
file over 5 MB, `422` for a PDF without extractable text, `404` when the
candidate does not exist, and `503` for database/query/update failures.

### Test the upload in Swagger

1. Start the API:

   ```powershell
   cd "D:\CandidateSense AI\backend"
   .\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
   ```

2. Open `http://127.0.0.1:8000/docs`.
3. Create or identify an existing candidate and copy its MongoDB `_id` string.
   The candidate creation response includes `inserted_candidate_id`.
4. Expand `POST /api/v1/candidates/{candidate_id}/resume`.
5. Click **Try it out**.
6. Enter the candidate ID in `candidate_id`.
7. Select a PDF in the `resume` file field.
8. Click **Execute**.

Swagger sends the selected file as `multipart/form-data`. Review the response
body and status code below the Execute button.

## Resume dependencies and setup

The resume feature requires the packages declared in
`backend/requirements.txt`, including `PyMuPDF` and `python-multipart`.
Install or update backend dependencies from the backend directory:

```powershell
cd "D:\CandidateSense AI\backend"
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Run the complete test suite from the project root:

```powershell
cd "D:\CandidateSense AI"
python -m pytest -v
```

The automated resume tests use in-memory PDF files and mocked MongoDB
operations; they do not require a live MongoDB Atlas connection.
