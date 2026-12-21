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
4. **Resume skill extraction** — identify catalog-listed technical skills from
   stored resume text. *(Complete)*
5. **Web application foundation** — build a React and TypeScript interface.
6. **Resume and job description analysis** — extract additional skills and show
   semantic matches and gaps.
7. **Interview support** — generate job-related questions and accept interview
   audio for transcription.
8. **Explainable assessment** — evaluate answers against a clear rubric and
   produce an evidence-based report for human review.
9. **Persistence and delivery** — add Docker-based
   development and deployment workflows.

## Proposed structure

```text
CandidateSense AI/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── database.py
│   │   ├── main.py
│   │   ├── schemas.py
│   │   └── skill_extraction.py
│   ├── tests/
│   │   ├── test_main.py
│   │   ├── test_candidates.py
│   │   ├── test_resume.py
│   │   └── test_skills.py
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

## Resume skill extraction

The backend can extract catalog-listed technical skills from resume text that
was already stored by the resume upload feature. This is dictionary/catalog-
based matching: it does not use an LLM, external API, or spaCy.

Matching is case-insensitive. The catalog maps aliases to canonical names,
prevents duplicates, and returns results in a deterministic catalog order.
For example:

- `py` maps to `Python`.
- `Fast API` maps to `FastAPI`.
- `Mongo` maps to `MongoDB`.
- `Postgres` maps to `PostgreSQL`.
- `Machine-Learning` maps to `Machine Learning`.

The catalog includes programming languages, frameworks, databases, AI/ML
terms, and tools. Matching uses word boundaries where appropriate to reduce
partial-word false positives.

### Extract skills

```text
POST /api/v1/candidates/{candidate_id}/skills/extract
```

The endpoint:

1. Converts the supplied candidate ID to a MongoDB `ObjectId`.
2. Finds the existing candidate document.
3. Reads its stored `resume_text`.
4. Extracts unique canonical skills from the maintainable technical skill
   catalog.
5. Updates only the existing candidate document.
6. Returns the extracted skills and count.

A candidate must already exist and must have non-empty `resume_text`. Invalid
candidate IDs receive `400`, missing candidates receive `404`, missing/empty
resume text receives `422`, and database lookup/update failures receive `503`.

### Example

Given resume text:

```text
Developed applications using Python, FastAPI, MongoDB and SQL.
```

The extracted canonical skill names are:

- Python
- FastAPI
- MongoDB
- SQL

The actual API response follows the catalog order. For this catalog, the
current response order is `Python`, `SQL`, `FastAPI`, `MongoDB`:

```json
{
  "status": "success",
  "candidate_id": "68e...",
  "extracted_skills": [
    "Python",
    "SQL",
    "FastAPI",
    "MongoDB"
  ],
  "skills_count": 4
}
```

The response field is named `skills_count`, while `extracted_skills` contains
the canonical names.

### MongoDB storage

The endpoint updates the existing candidate document with:

- `extracted_skills`: a list of unique canonical skill names.
- `skills_extracted_at`: the UTC extraction timestamp.

The update uses `$set`, so existing candidate fields and resume fields are
preserved. It does not create a duplicate candidate. Calling extraction again
replaces the extracted skill list and timestamp.

### Limitations

- Only skills maintained in the catalog can be identified.
- Aliases and canonical names must be maintained manually.
- Dictionary matching is not semantic or AI-based extraction.
- It may miss unknown skills or uncommon terminology.
- OCR/scanned PDF limitations from Day 5 remain: resume text must contain
  extractable text.

### Skill extraction tests

The test suite covers service matching, aliases, duplicate prevention,
partial-word protection, deterministic catalog order, API success/error
handling, MongoDB update fields, UTC timestamps, and preservation of existing
candidate fields.

Run all tests from the project root:

```powershell
cd "D:\CandidateSense AI"
python -m pytest -v
```

## Job description skill extraction

The job description endpoint extracts catalog-listed technical skills from
submitted job description text. It reuses the same shared technical skill
catalog and extraction service used for resume skill extraction. Matching is
case-insensitive, aliases are normalized to canonical names, duplicate skills
are returned only once, and results follow deterministic catalog order.

The endpoint does not use MongoDB or persist the submitted job description.
It does not call an external API or LLM.

### Endpoint

```text
POST /api/v1/job-descriptions/extract-skills
```

The request body must contain a `job_description` string:

```json
{
  "job_description": "We are looking for a Python developer with experience in FastAPI, MongoDB, SQL, Machine Learning and Docker."
}
```

Missing, empty, or whitespace-only `job_description` values receive HTTP 422.
Text with no catalog matches returns HTTP 200 with an empty skill list and
count 0.

### Example successful response

The shared catalog returns deterministic catalog order rather than the order
in which skills appear in the text. For the example request, the current
response is:

```json
{
  "status": "success",
  "extracted_skills": [
    "Python",
    "SQL",
    "FastAPI",
    "MongoDB",
    "Machine Learning",
    "Docker"
  ],
  "skills_count": 6
}
```

### Curl example

With the API running at `http://127.0.0.1:8000`, run this command in
PowerShell:

```powershell
curl.exe -X POST "http://127.0.0.1:8000/api/v1/job-descriptions/extract-skills" `
  -H "Content-Type: application/json" `
  --data-raw '{"job_description":"We are looking for a Python developer with experience in FastAPI, MongoDB, SQL, Machine Learning and Docker."}'
```

Only skills maintained in the shared catalog can be identified. This feature
is dictionary/catalog matching, not semantic or AI-based extraction.

## Resume vs job description skill matching

The matching endpoint compares a candidate's already-extracted resume skills
with technical skills recognized in a job description. It reuses the shared
technical skill catalog and does not use an LLM or external API.

The candidate's `extracted_skills` field must already exist because the
endpoint reads resume skill state from the candidate document. It does not
re-extract or update resume skills and does not store or persist the submitted
job description.

### Endpoint

```text
POST /api/v1/candidates/{candidate_id}/match-job-description
```

Example JSON request:

```json
{
  "job_description": "We need a Python developer with FastAPI, MongoDB and Docker experience."
}
```

### Response fields

A successful response includes:

- `status`: operation status.
- `candidate_id`: the candidate ID used for the lookup.
- `job_description_skills`: unique, canonical JD skills in catalog order.
- `resume_skills`: unique, canonical stored resume skills in catalog order.
- `matched_skills`: required JD skills also present in the resume.
- `missing_skills`: required JD skills absent from the resume.
- `additional_skills`: resume skills not requested by the JD.
- `match_percentage`: matched required skills divided by required JD skills,
  rounded to one decimal place.
- `total_required_skills`: number of unique recognizable JD skills.
- `matched_skills_count`: number of matched required skills.
- `missing_skills_count`: number of missing required skills.

The percentage is calculated as:

```text
match_percentage = (matched required skills / total required skills) * 100
```

The percentage is rounded to one decimal place. If recognizable JD skills are
present, an empty resume skill list produces `0.0`. The API rejects a JD with
no recognizable catalog skills instead of dividing by zero.

For example, with required skills `Python`, `FastAPI`, `MongoDB`, and `Docker`
and resume skills `Python`, `FastAPI`, `MongoDB`, and `JavaScript`, the report
would contain 3 matched skills, 1 missing skill, 75.0%, and `JavaScript` as
an additional resume skill.

A response for that example has this shape:

```json
{
  "status": "success",
  "candidate_id": "68e...",
  "job_description_skills": ["Python", "FastAPI", "MongoDB", "Docker"],
  "resume_skills": ["Python", "JavaScript", "FastAPI", "MongoDB"],
  "matched_skills": ["Python", "FastAPI", "MongoDB"],
  "missing_skills": ["Docker"],
  "additional_skills": ["JavaScript"],
  "match_percentage": 75.0,
  "total_required_skills": 4,
  "matched_skills_count": 3,
  "missing_skills_count": 1
}
```

### Validation and error cases

- `400`: candidate ID is invalid.
- `404`: candidate does not exist.
- `422`: resume skills have not been extracted, the job description is missing/
  empty/whitespace-only or incorrect, or no recognizable technical skills are
  found in the job description.
- `503`: MongoDB candidate lookup is unavailable or fails.
