import streamlit as st
import os
import sys
from pathlib import Path

# Ensure the project root is on sys.path so local "utils" package can be imported reliably
sys.path.insert(0, str(Path(__file__).resolve().parent))

from utils.keyword_extractor import extract_keywords
from utils.ats_checker import check_ats_compatibility
try:
    score_file = Path(__file__).resolve().parent.joinpath("utils", "score_calculator.py")
    import importlib.util
    spec = importlib.util.spec_from_file_location("utils.score_calculator", str(score_file))
    module = importlib.util.module_from_spec(spec)
    sys.modules["utils.score_calculator"] = module
    spec.loader.exec_module(module)
    calculate_match_score = module.calculate_match_score
except Exception:
    # Fallback: load module directly from file path in case import resolution fails in the devcontainer
    score_file = Path(__file__).resolve().parent.joinpath("utils", "score_calculator.py")
    if score_file.exists():
        import importlib.util
        spec = importlib.util.spec_from_file_location("utils.score_calculator", str(score_file))
        module = importlib.util.module_from_spec(spec)
        sys.modules["utils.score_calculator"] = module
        spec.loader.exec_module(module)
        calculate_match_score = module.calculate_match_score
    else:
        raise ImportError(f"Could not import calculate_match_score; file not found at: {score_file}")
from pathlib import Path
import sys
print("app.py:", Path(__file__).resolve())
print("sys.path[0:5]:", sys.path[:5])
print("score file exists:", Path(__file__).resolve().parent.joinpath("utils/score_calculator.py").exists())
from utils.ai_analyzer import improve_bullet_point, get_ai_insights
import PyPDF2
import io

# Page config
st.set_page_config(
    page_title="ResumeRadar - AI Resume Analyzer",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better UI
st.markdown("""
<style>
    .main {
        padding: 2rem;
    }
    .stProgress > div > div > div > div {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        margin: 0.5rem 0;
    }
    .keyword-chip {
        display: inline-block;
        padding: 0.3rem 0.8rem;
        margin: 0.3rem;
        border-radius: 20px;
        font-size: 0.9rem;
    }
    .matched {
        background-color: #10b981;
        color: white;
    }
    .missing {
        background-color: #ef4444;
        color: white;
    }
</style>
""", unsafe_allow_html=True)

# Title
st.title("🎯 ResumeRadar")
st.markdown("### AI-Powered Resume Analyzer - Beat the ATS, Land the Interview")


# Sidebar
with st.sidebar:
    st.header("📋 Instructions")
    st.markdown("""
    1. **Paste job description** or upload job posting
    2. **Upload your resume** (PDF/TXT) or paste text
    3. **Click Analyze** to get instant feedback
    4. **Improve bullets** with AI suggestions
    5. **Download** your optimized resume
    """)
    
    st.divider()
    
    st.header("⚙️ Settings")
    analysis_depth = st.selectbox(
        "Analysis Depth",
        ["Quick Scan", "Deep Analysis", "Full Report"],
        index=1
    )
    
    include_ai = st.checkbox("Include AI Insights", value=True)
    show_examples = st.checkbox("Show Improvement Examples", value=True)

# Main content area - Two columns
col1, col2 = st.columns(2)

with col1:
    st.header("📄 Job Description")
    job_input_method = st.radio(
        "Input method:",
        ["Paste Text", "Upload File"],
        horizontal=True
    )
    
    if job_input_method == "Paste Text":
        job_description = st.text_area(
            "Paste the job description here:",
            height=300,
            placeholder="Paste the full job description including requirements, responsibilities, and qualifications..."
        )
    else:
        job_file = st.file_uploader(
            "Upload job description (TXT/PDF)",
            type=['txt', 'pdf'],
            key="job_file"
        )
        job_description = ""
        if job_file:
            if job_file.type == "application/pdf":
                pdf_reader = PyPDF2.PdfReader(io.BytesIO(job_file.read()))
                job_description = "\n".join([page.extract_text() for page in pdf_reader.pages])
            else:
                job_description = job_file.read().decode('utf-8')
            st.text_area("Extracted text:", job_description, height=200, disabled=True)

with col2:
    st.header("📝 Your Resume")
    resume_input_method = st.radio(
        "Input method:",
        ["Paste Text", "Upload PDF"],
        horizontal=True
    )
    
    if resume_input_method == "Paste Text":
        resume_text = st.text_area(
            "Paste your resume text here:",
            height=300,
            placeholder="Paste your complete resume text including all sections..."
        )
    else:
        resume_file = st.file_uploader(
            "Upload resume (PDF/TXT)",
            type=['pdf', 'txt'],
            key="resume_file"
        )
        resume_text = ""
        if resume_file:
            if resume_file.type == "application/pdf":
                pdf_reader = PyPDF2.PdfReader(io.BytesIO(resume_file.read()))
                resume_text = "\n".join([page.extract_text() for page in pdf_reader.pages])
            else:
                resume_text = resume_file.read().decode('utf-8')
            st.text_area("Extracted text:", resume_text, height=200, disabled=True)

# Analyze button
st.divider()

if st.button("🔍 Analyze Resume", type="primary", use_container_width=True):
    if not job_description or not resume_text:
        st.error("⚠️ Please provide both job description and resume!")
    else:
        with st.spinner("🤖 Analyzing your resume... This may take 10-30 seconds"):
            try:
                # Calculate match score
                score_data = calculate_match_score(resume_text, job_description)
                
                # Display results
                st.success("✅ Analysis Complete!")
                
                # Overall Score - Big display
                st.markdown("## 📊 Match Score")
                
                score_col1, score_col2, score_col3 = st.columns(3)
                
                with score_col1:
                    score = score_data['overall_score']
                    color = "🟢" if score >= 75 else "🟡" if score >= 50 else "🔴"
                    st.metric(
                        label="Overall Match",
                        value=f"{score}%",
                        delta=f"{color} {'Excellent' if score >= 75 else 'Good' if score >= 50 else 'Needs Work'}"
                    )
                
                with score_col2:
                    st.metric(
                        label="Keywords Matched",
                        value=f"{len(score_data['matched_keywords'])}",
                        delta=f"Missing: {len(score_data['missing_keywords'])}"
                    )
                
                with score_col3:
                    ats_score = score_data['ats_score']
                    st.metric(
                        label="ATS Compatible",
                        value=f"{ats_score}%",
                        delta="✓ Pass" if ats_score >= 70 else "✗ Issues Found"
                    )
                
                # Progress bar
                st.progress(score / 100)
                
                st.divider()
                
                # Detailed Breakdown
                st.markdown("## 📈 Detailed Breakdown")
                
                breakdown_col1, breakdown_col2 = st.columns(2)
                
                with breakdown_col1:
                    st.markdown("### ✅ Matched Keywords")
                    if score_data['matched_keywords']:
                        keywords_html = "".join([
                            f'<span class="keyword-chip matched">{kw}</span>' 
                            for kw in score_data['matched_keywords'][:15]
                        ])
                        st.markdown(keywords_html, unsafe_allow_html=True)
                    else:
                        st.info("No matching keywords found")
                
                with breakdown_col2:
                    st.markdown("### ❌ Missing Keywords")
                    if score_data['missing_keywords']:
                        keywords_html = "".join([
                            f'<span class="keyword-chip missing">{kw}</span>' 
                            for kw in score_data['missing_keywords'][:15]
                        ])
                        st.markdown(keywords_html, unsafe_allow_html=True)
                    else:
                        st.success("All important keywords present!")
                
                st.divider()
                
                # ATS Issues
                if score_data['ats_issues']:
                    st.markdown("## ⚠️ ATS Compatibility Issues")
                    for issue in score_data['ats_issues']:
                        with st.expander(f"🔧 {issue['issue']}", expanded=False):
                            st.markdown(f"**Fix:** {issue['fix']}")
                            if issue['severity'] == 'high':
                                st.error("High priority - fix immediately!")
                            elif issue['severity'] == 'medium':
                                st.warning("Medium priority - should fix")
                            else:
                                st.info("Low priority - consider fixing")
                
                st.divider()
                
                # Quick Wins
                if score_data.get('quick_wins'):
                    st.markdown("## 🎯 Quick Wins (Easy Improvements)")
                    for i, win in enumerate(score_data['quick_wins'], 1):
                        st.markdown(f"""
                        **{i}. {win['action']}**
                        - Expected Impact: +{win['impact']} points
                        - Effort: {win['effort']}
                        """)
                
                st.divider()
                
                # AI Insights
                if include_ai and st.session_state.get('anthropic_available', True):
                    st.markdown("## 🤖 AI Insights")
                    with st.spinner("Getting AI-powered insights..."):
                        try:
                            ai_insights = get_ai_insights(job_description, resume_text, score_data)
                            st.info(ai_insights)
                        except Exception as e:
                            st.warning(f"AI insights unavailable: {str(e)}")
                            st.session_state['anthropic_available'] = False
                
                st.divider()
                
                # Bullet Point Improver
                st.markdown("## ✨ AI Bullet Point Improver")
                st.markdown("Paste any bullet point from your resume to get AI-powered improvements:")
                
                bullet_input = st.text_area(
                    "Your bullet point:",
                    placeholder="e.g., Worked on frontend development using React",
                    height=100
                )
                
                if st.button("🚀 Improve This Bullet", use_container_width=True):
                    if bullet_input:
                        with st.spinner("AI is rewriting your bullet point..."):
                            try:
                                improvements = improve_bullet_point(
                                    bullet_input, 
                                    job_description, 
                                    "Software Engineer"  # Can be extracted from job title
                                )
                                
                                st.markdown("### Original:")
                                st.markdown(f"*{bullet_input}*")
                                
                                st.markdown("### Improved Versions:")
                                
                                for version in improvements['versions']:
                                    with st.expander(f"📝 {version['type'].title()} Version (Impact: {version['impact_score']}/100)", expanded=True):
                                        st.markdown(f"**{version['text']}**")
                                        st.caption(f"💡 Why: {version['reasoning']}")
                                        if st.button(f"Copy {version['type']}", key=f"copy_{version['type']}"):
                                            st.code(version['text'])
                                            st.success("✓ Copied! Use Ctrl+C to copy from the box above")
                                
                                if improvements.get('suggested_metrics'):
                                    st.info(f"💡 Suggested metrics to add: {', '.join(improvements['suggested_metrics'])}")
                                    
                            except Exception as e:
                                st.error(f"Failed to improve bullet: {str(e)}")
                    else:
                        st.warning("Please enter a bullet point to improve")
                
                # Download report
                st.divider()
                st.markdown("## 📥 Export Results")
                
                report = f"""
RESUME ANALYSIS REPORT
Generated by ResumeRadar

OVERALL MATCH SCORE: {score}%

BREAKDOWN:
- Keywords Matched: {len(score_data['matched_keywords'])}
- Keywords Missing: {len(score_data['missing_keywords'])}
- ATS Compatibility: {ats_score}%

MATCHED KEYWORDS:
{', '.join(score_data['matched_keywords'])}

MISSING KEYWORDS (Add These):
{', '.join(score_data['missing_keywords'])}

ATS ISSUES:
{chr(10).join([f"- {issue['issue']}: {issue['fix']}" for issue in score_data['ats_issues']])}

QUICK WINS:
{chr(10).join([f"{i}. {win['action']} (Impact: +{win['impact']} points)" for i, win in enumerate(score_data.get('quick_wins', []), 1)])}
"""
                
                st.download_button(
                    label="📄 Download Full Report",
                    data=report,
                    file_name="resume_analysis_report.txt",
                    mime="text/plain",
                    use_container_width=True
                )
                
            except Exception as e:
                st.error(f"❌ Analysis failed: {str(e)}")
                st.exception(e)

# Footer
st.divider()
st.markdown("""
<div style='text-align: center; color: #666; padding: 2rem;'>
    Made with ❤️ using Streamlit | ResumeRadar v1.0<br>
    <small>Powered by Claude AI | Beat the ATS, Land the Interview</small>
</div>
""", unsafe_allow_html=True)