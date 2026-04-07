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
    job_description_file: UploadFile | None = File(default=None),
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

    jd_parts: list[str] = []
    if job_description and job_description.strip():
        jd_parts.append(job_description.strip())

    if job_description_file:
        jd_content = await job_description_file.read()
        if jd_content:
            try:
                jd_text = extract_text(job_description_file.filename or "job_description.txt", jd_content)
                if jd_text.strip():
                    jd_parts.append(jd_text.strip())
            except ValueError as exc:
                raise HTTPException(status_code=400, detail=f"Invalid job description file: {exc}") from exc

    combined_jd = "\n".join(jd_parts) if jd_parts else None

    result = score_resume(resume_text, combined_jd)
    return AnalysisResponse(**result)
