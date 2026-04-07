from pydantic import BaseModel, Field


class Suggestion(BaseModel):
    priority: str = Field(description="high | medium | low")
    category: str
    message: str


class AnalysisResponse(BaseModel):
    ats_score: int = Field(ge=0, le=100)
    section_scores: dict[str, int]
    missing_keywords: list[str]
    suggestions: list[Suggestion]
    extracted_sections: list[str]
