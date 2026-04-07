# Resume Analyzer (ResumeLens MVP)

A full-stack, deployable MVP for ATS-oriented resume analysis.

## What this includes

- **Backend (FastAPI)**
  - Resume upload endpoint (`PDF`, `DOCX`, `TXT`)
  - Text extraction pipeline
  - Heuristic ATS scoring (0–100)
  - Job description keyword alignment
  - Prioritized actionable suggestions
- **Frontend (React + Vite)**
  - Upload resume
  - Optional job description input
  - Trigger analysis
  - Visualize score, section-level metrics, suggestions, and missing keywords

---

## Repository Structure

```text
backend/
  app/
    main.py                # API routes
    models.py              # Response models
    services/
      extraction.py        # File text extraction
      analyzer.py          # Scoring + suggestions
  tests/
    test_analyzer.py
  pyproject.toml

frontend/
  src/
    App.jsx
    main.jsx
    styles.css
  package.json
  vite.config.js
```

---

## Quick Start

### 1) Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
uvicorn app.main:app --reload --port 8000
```

### 2) Frontend

```bash
cd frontend
npm install
npm run dev
```

The frontend calls `http://localhost:8000` by default.

If needed, override with:

```bash
VITE_API_BASE=http://localhost:8000 npm run dev
```

---

## API

### `GET /health`

Returns service status:

```json
{ "status": "ok" }
```

### `POST /analyze`

`multipart/form-data`

- `resume` (required): PDF/DOCX/TXT file
- `job_description` (optional): plain text
- `job_description_file` (optional): PDF/DOCX/TXT file

Response:

```json
{
  "ats_score": 78,
  "section_scores": {
    "structure": 83,
    "length": 91,
    "formatting": 70,
    "content_strength": 76,
    "jd_alignment": 72
  },
  "missing_keywords": ["kubernetes", "terraform"],
  "suggestions": [
    { "priority": "high", "category": "Keyword Match", "message": "..." }
  ],
  "extracted_sections": ["experience", "education", "skills"]
}
```

---

## Notes

- This is a **Phase 1 stateless MVP** (no authentication, no database).
- The scoring logic is modular and can later be replaced with richer NLP/ML models.
- Backend guarantees at least **4 suggestions** (up to 10) in analysis output.
- `jd_alignment` is only returned when a job description (text or file) is provided.
