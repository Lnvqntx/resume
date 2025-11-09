import re
from collections import Counter

def extract_keywords(text):
    """Extract important keywords from text"""
    
    # Common tech skills and terms
    common_skills = [
        'python', 'java', 'javascript', 'typescript', 'react', 'node',
        'sql', 'aws', 'docker', 'kubernetes', 'agile', 'scrum',
        'machine learning', 'data science', 'frontend', 'backend',
        'full stack', 'devops', 'ci/cd', 'rest api', 'graphql',
        'mongodb', 'postgresql', 'redis', 'git', 'github',
        'leadership', 'communication', 'teamwork', 'problem solving'
    ]
    
    text_lower = text.lower()
    found_keywords = set()
    
    # Find common skills
    for skill in common_skills:
        if skill in text_lower:
            found_keywords.add(skill)
    
    # Extract capitalized terms (technologies/frameworks)
    capitalized = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', text)
    for term in capitalized:
        if len(term) > 3 and term.lower() not in ['the', 'and', 'but']:
            found_keywords.add(term.lower())
    
    # Extract multi-word phrases
    phrases = re.findall(r'\b(?:[a-z]+\s+){1,2}(?:developer|engineer|manager|analyst|scientist)\b', text_lower)
    found_keywords.update(phrases)
    
    # Extract years of experience
    experience = re.findall(r'(\d+)\+?\s*(?:years?|yrs?)\s+(?:of\s+)?experience', text_lower)
    if experience:
        found_keywords.add(f"{experience[0]} years experience")
    
    # Extract degree requirements
    degrees = re.findall(r'\b(bachelor|master|phd|mba|doctorate)(?:\'?s)?\b', text_lower)
    found_keywords.update(degrees)
    
    return list(found_keywords)


def compare_keywords(job_keywords, resume_keywords):
    """Compare keywords between job and resume"""
    job_set = set(kw.lower() for kw in job_keywords)
    resume_set = set(kw.lower() for kw in resume_keywords)
    
    matched = job_set & resume_set
    missing = job_set - resume_set
    
    return {
        'matched': list(matched),
        'missing': list(missing),
        'match_percentage': (len(matched) / len(job_set) * 100) if job_set else 0
    }