from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from app.models import AnalysisResponse
from app.services.analyzer import score_resume
from app.services.extraction import extract_text

app = FastAPI(title="Resume Analyzer API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/analyze", response_model=AnalysisResponse)
async def analyze_resume(
    resume: UploadFile = File(...),
    job_description: str | None = Form(default=None),
) -> AnalysisResponse:
    content = await resume.read()
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded resume is empty.")

    try:
        resume_text = extract_text(resume.filename or "resume.txt", content)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    if len(resume_text) < 30:
        raise HTTPException(status_code=400, detail="Could not extract enough resume text.")

    result = score_resume(resume_text, job_description)
    return AnalysisResponse(**result)
