import anthropic
import os
import json
import streamlit as st

def get_anthropic_client():
    """Get Anthropic client with API key"""
    api_key = st.secrets.get("ANTHROPIC_API_KEY") or os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise ValueError("Anthropic API key not found")
    return anthropic.Anthropic(api_key=api_key)

def improve_bullet_point(bullet, job_context, target_role):
    """Use Claude to improve a resume bullet point"""
    
    client = get_anthropic_client()
    
    prompt = f"""You are an expert resume writer. Improve this resume bullet point for a {target_role} role.

Original: "{bullet}"

Job Context: {job_context[:500]}

Create 3 improved versions:
1. ACHIEVEMENT-FOCUSED: Emphasize impact and results
2. METRIC-HEAVY: Add specific numbers/percentages
3. KEYWORD-OPTIMIZED: Incorporate job-relevant keywords

For each version:
- Start with strong action verb
- Keep under 25 words
- Make ATS-friendly
- Include quantifiable results

Return ONLY valid JSON:
{{
  "versions": [
    {{"type": "achievement", "text": "...", "reasoning": "...", "impact_score": 85}},
    {{"type": "metrics", "text": "...", "reasoning": "...", "impact_score": 90}},
    {{"type": "keywords", "text": "...", "reasoning": "...", "impact_score": 80}}
  ],
  "suggested_metrics": ["metric1", "metric2"]
}}"""

    try:
        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1500,
            messages=[{"role": "user", "content": prompt}]
        )
        
        response_text = message.content[0].text
        
        # Clean markdown code blocks if present
        if "```json" in response_text:
            response_text = response_text.split("```json")[1].split("```")[0].strip()
        elif "```" in response_text:
            response_text = response_text.split("```")[1].split("```")[0].strip()
        
        return json.loads(response_text)
        
    except Exception as e:
        # Fallback if AI fails
        return {
            'versions': [
                {
                    'type': 'improved',
                    'text': f"Led {bullet.lower().replace('worked on', '').strip()}, achieving measurable results",
                    'reasoning': 'Added action verb and results focus',
                    'impact_score': 70
                }
            ],
            'suggested_metrics': ['Add numbers', 'Add percentages', 'Add time saved']
        }

def get_ai_insights(job_description, resume_text, score_data):
    """Get AI-powered insights about the resume"""
    
    client = get_anthropic_client()
    
    prompt = f"""You are a career coach. Analyze this resume vs job description.

Resume Summary: {resume_text[:1000]}...

Job Requirements: {job_description[:1000]}...

Current Score: {score_data['overall_score']}/100

Provide 3-4 sentences of specific, actionable feedback:
1. The BIGGEST weakness in this resume for this job
2. ONE concrete action to improve score by 10+ points
3. ONE overlooked strength in the resume

Be direct and specific. No generic advice."""

    try:
        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=300,
            messages=[{"role": "user", "content": prompt}]
        )
        
        return message.content[0].text
        
    except Exception as e:
        return f"AI insights unavailable: {str(e)}"