from app.services.analyzer import score_resume


def test_score_resume_returns_valid_shape() -> None:
    resume_text = """
    SUMMARY
    Software engineer with 5 years of experience.

    EXPERIENCE
    - Led migration to cloud infrastructure, reducing costs by 20%.
    - Built REST APIs in Python and FastAPI.

    EDUCATION
    B.S. in Computer Science

    SKILLS
    Python, FastAPI, SQL, AWS
    """

    job_description = "Looking for Python engineer with FastAPI, AWS, SQL, and CI/CD experience."
    result = score_resume(resume_text, job_description)

    assert 0 <= result["ats_score"] <= 100
    assert "section_scores" in result
    assert "jd_alignment" in result["section_scores"]
    assert isinstance(result["suggestions"], list)
    assert 4 <= len(result["suggestions"]) <= 10


def test_score_resume_without_jd_does_not_return_jd_alignment() -> None:
    resume_text = """
    SUMMARY
    Product-focused software engineer.

    EXPERIENCE
    - Improved API performance by 30%.

    EDUCATION
    B.Tech

    SKILLS
    Python, FastAPI
    """
    result = score_resume(resume_text, None)

    assert "jd_alignment" not in result["section_scores"]
