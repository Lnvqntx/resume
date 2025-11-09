def calculate_match_score(resume_text: str, job_description: str) -> dict:
    """
    Minimal stub used during development so imports succeed.
    Replace with real scoring logic later.
    """
    return {
        "overall_score": 70,
        "matched_keywords": ["Python", "Streamlit", "AI"],
        "missing_keywords": ["Leadership", "AWS"],
        "ats_score": 80,
        "ats_issues": [],
        "quick_wins": [{"action": "Add leadership examples", "impact": 5, "effort": "Low"}],
    }
