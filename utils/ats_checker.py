import re

def check_ats_compatibility(resume_text):
    """Check resume for ATS compatibility issues"""
    issues = []
    
    # Check for section headers
    if not re.search(r'\b(experience|work history)\b', resume_text, re.I):
        issues.append({
            'severity': 'high',
            'issue': 'Missing "Experience" section header',
            'fix': 'Add clear section header: "EXPERIENCE" or "WORK HISTORY"'
        })
    
    if not re.search(r'\beducation\b', resume_text, re.I):
        issues.append({
            'severity': 'medium',
            'issue': 'Missing "Education" section',
            'fix': 'Add "EDUCATION" section with degree and institution'
        })
    
    if not re.search(r'\bskills\b', resume_text, re.I):
        issues.append({
            'severity': 'medium',
            'issue': 'Missing "Skills" section',
            'fix': 'Add "SKILLS" section listing technical abilities'
        })
    
    # Check for contact info
    if not re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', resume_text):
        issues.append({
            'severity': 'high',
            'issue': 'No email address found',
            'fix': 'Add your email address at the top of resume'
        })
    
    if not re.search(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', resume_text):
        issues.append({
            'severity': 'medium',
            'issue': 'No phone number found',
            'fix': 'Add your phone number in format: (123) 456-7890'
        })
    
    # Check for personal pronouns (should avoid in resume)
    pronouns = re.findall(r'\b(I|me|my|we|our)\b', resume_text, re.I)
    if pronouns:
        issues.append({
            'severity': 'low',
            'issue': f'Contains {len(pronouns)} personal pronouns',
            'fix': 'Remove "I, me, my" - use action verbs: "Led", "Developed", "Managed"'
        })
    
    # Check for special characters
    special_chars = re.findall(r'[★●■◆►]', resume_text)
    if special_chars:
        issues.append({
            'severity': 'medium',
            'issue': 'Contains special characters for bullets',
            'fix': 'Replace with standard bullets (•) or hyphens (-)'
        })
    
    # Check resume length
    word_count = len(resume_text.split())
    if word_count < 200:
        issues.append({
            'severity': 'high',
            'issue': 'Resume too short (less than 200 words)',
            'fix': 'Add more detail about your experience and achievements'
        })
    elif word_count > 1000:
        issues.append({
            'severity': 'low',
            'issue': 'Resume too long (over 1000 words)',
            'fix': 'Consider condensing to 1-2 pages for better readability'
        })
    
    # Calculate ATS score
    penalty_points = {
        'high': 20,
        'medium': 10,
        'low': 5
    }
    
    total_penalty = sum(penalty_points[issue['severity']] for issue in issues)
    ats_score = max(0, 100 - total_penalty)
    
    return {
        'score': ats_score,
        'issues': issues
    }