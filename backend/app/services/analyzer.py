from __future__ import annotations

import re
from collections import Counter

from app.models import Suggestion

COMMON_SECTIONS = [
    "summary",
    "experience",
    "education",
    "skills",
    "projects",
    "certifications",
]

ACTION_VERBS = {
    "led",
    "built",
    "implemented",
    "optimized",
    "designed",
    "improved",
    "delivered",
    "created",
    "developed",
    "launched",
}

STOPWORDS = {
    "the",
    "a",
    "an",
    "in",
    "on",
    "for",
    "and",
    "to",
    "of",
    "with",
    "is",
    "are",
    "as",
    "by",
    "or",
    "from",
    "at",
    "be",
    "this",
    "that",
}


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-zA-Z][a-zA-Z\-\+\.]{1,}", text.lower())


def detect_sections(text: str) -> list[str]:
    lower = text.lower()
    return [section for section in COMMON_SECTIONS if section in lower]


def extract_keywords(text: str, top_k: int = 20) -> list[str]:
    words = [w for w in tokenize(text) if w not in STOPWORDS and len(w) > 2]
    return [word for word, _ in Counter(words).most_common(top_k)]


def score_resume(resume_text: str, job_description: str | None) -> dict:
    words = tokenize(resume_text)
    word_count = len(words)
    sections = detect_sections(resume_text)

    structure_score = min(100, int((len(sections) / len(COMMON_SECTIONS)) * 100))
    length_score = 100 if 300 <= word_count <= 900 else max(40, 100 - abs(word_count - 600) // 6)

    bullets = re.findall(r"^\s*[-•*]", resume_text, flags=re.MULTILINE)
    bullet_score = min(100, 40 + len(bullets) * 5)

    verb_hits = sum(1 for w in words if w in ACTION_VERBS)
    action_score = min(100, 45 + verb_hits * 8)

    missing_keywords: list[str] = []
    jd_score: int | None = None
    if job_description and job_description.strip():
        jd_keywords = extract_keywords(job_description, top_k=25)
        resume_keywords = set(extract_keywords(resume_text, top_k=80))
        matched = [kw for kw in jd_keywords if kw in resume_keywords]
        missing_keywords = [kw for kw in jd_keywords if kw not in resume_keywords][:10]
        jd_score = int((len(matched) / max(1, len(jd_keywords))) * 100)

    scoring_components: dict[str, tuple[int, float]] = {
        "structure": (structure_score, 0.31),
        "length": (length_score, 0.24),
        "formatting": (bullet_score, 0.24),
        "content_strength": (action_score, 0.21),
    }
    if jd_score is not None:
        scoring_components = {
            **scoring_components,
            "jd_alignment": (jd_score, 0.2),
            "structure": (structure_score, 0.25),
            "length": (length_score, 0.2),
            "formatting": (bullet_score, 0.2),
            "content_strength": (action_score, 0.15),
        }

    final_score = int(sum(score * weight for score, weight in scoring_components.values()))

    suggestions: list[Suggestion] = []
    if len(sections) < 4:
        suggestions.append(
            Suggestion(
                priority="high",
                category="Sectioning",
                message="Add clear section headers (Summary, Experience, Education, Skills) for ATS readability.",
            )
        )
    if word_count < 250 or word_count > 1000:
        suggestions.append(
            Suggestion(
                priority="high",
                category="Content Length",
                message="Keep resume length concise (roughly 1–2 pages, 300–900 words).",
            )
        )
    if len(bullets) < 6:
        suggestions.append(
            Suggestion(
                priority="medium",
                category="Bullet Points",
                message="Use more bullet points to make achievements scannable and ATS-friendly.",
            )
        )
    if verb_hits < 8:
        suggestions.append(
            Suggestion(
                priority="medium",
                category="Impact Language",
                message="Start bullets with strong action verbs and include measurable outcomes where possible.",
            )
        )
    if missing_keywords:
        suggestions.append(
            Suggestion(
                priority="high",
                category="Keyword Match",
                message=f"Consider adding relevant JD terms naturally: {', '.join(missing_keywords[:6])}.",
            )
        )

    if not suggestions:
        suggestions.append(
            Suggestion(
                priority="low",
                category="Polish",
                message="Great baseline. Improve clarity by tightening wording and quantifying top achievements.",
            )
        )

    fallback_pool = [
        Suggestion(
            priority="medium",
            category="Formatting",
            message="Use consistent date formats and alignment across all sections.",
        ),
        Suggestion(
            priority="medium",
            category="Skills",
            message="Group technical and domain skills to improve recruiter scan speed.",
        ),
        Suggestion(
            priority="low",
            category="Clarity",
            message="Keep bullets concise: one achievement per bullet with a clear outcome.",
        ),
        Suggestion(
            priority="low",
            category="ATS Optimization",
            message="Avoid graphics-heavy templates and use standard headings for better parsing.",
        ),
    ]

    for fallback in fallback_pool:
        if len(suggestions) >= 4:
            break
        if all(existing.category != fallback.category for existing in suggestions):
            suggestions.append(fallback)

    section_scores = {name: score for name, (score, _) in scoring_components.items()}

    return {
        "ats_score": max(0, min(100, final_score)),
        "section_scores": section_scores,
        "missing_keywords": missing_keywords,
        "suggestions": suggestions[:10],
        "extracted_sections": sections,
    }
