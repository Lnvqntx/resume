from utils.keyword_extractor import extract_keywords, compare_keywords
from utils.ats_checker import check_ats_compatibility

def calculate_match_score(resume_text, job_description):
    """Calculate overall match score between resume and job"""
    
    # Extract keywords
    job_keywords = extract_keywords(job_description)
    resume_keywords = extract_keywords(resume_text)
    
    # Compare keywords
    comparison = compare_keywords(job_keywords, resume_keywords)
    
    # Check ATS compatibility
    ats_result = check_ats_compatibility(resume_text)
    
    # Calculate weighted overall score
    keyword_score = comparison['match_percentage']
    ats_score = ats_result['score']
    
    # Weighted average (60% keywords, 40% ATS)
    overall_score = int(keyword_score * 0.6 + ats_score * 0.4)
    
    # Generate quick wins
    quick_wins = []
    
    if comparison['missing'][:5]:
        quick_wins.append({
            'action': f"Add these keywords: {', '.join(comparison['missing'][:5])}",
            'impact': 15,
            'effort': 'easy'
        })
    
    if ats_result['issues']:
        quick_wins.append({
            'action': ats_result['issues'][0]['fix'],
            'impact': 10,
            'effort': 'easy'
        })
    
    return {
        'overall_score': overall_score,
        'keyword_score': int(keyword_score),
        'ats_score': ats_score,
        'matched_keywords': comparison['matched'],
        'missing_keywords': comparison['missing'],
        'ats_issues': ats_result['issues'],
        'quick_wins': quick_wins
    }