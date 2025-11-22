import streamlit as st
import sys
import os
from pathlib import Path

# Add parent directories to path
parent_dir = str(Path(__file__).parent.parent)
grandparent_dir = str(Path(__file__).parent.parent.parent)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)
if grandparent_dir not in sys.path:
    sys.path.insert(0, grandparent_dir)

st.set_page_config(page_title="References", page_icon="📄", layout="wide")

st.title("📄 Reference Documents")

st.markdown("""
Edit your reference documents that are used to personalize job analyses.
These documents are shared between the CLI and GUI versions of Job Agent.
""")

# Get references directory
ref_dir = os.path.join(grandparent_dir, "JobAgent", "references")

# Document tabs
tab1, tab2, tab3, tab4 = st.tabs(["📝 Resume", "💼 Job Blurbs", "✉️ Cover Letter Guide", "🎙️ Interview Stories"])

with tab1:
    st.subheader("Resume")
    resume_path = os.path.join(ref_dir, "resume.txt")
    
    if os.path.exists(resume_path):
        with open(resume_path, 'r', encoding='utf-8') as f:
            resume_content = f.read()
    else:
        resume_content = ""
    
    new_resume = st.text_area(
        "Resume Content",
        value=resume_content,
        height=400,
        help="Paste your resume here. This will be used for tailoring suggestions."
    )
    
    col1, col2 = st.columns([1, 5])
    with col1:
        if st.button("💾 Save Resume", use_container_width=True):
            with open(resume_path, 'w', encoding='utf-8') as f:
                f.write(new_resume)
            st.success("Resume saved!")
    with col2:
        if st.button("🔄 Reset", key="reset_resume"):
            st.rerun()

with tab2:
    st.subheader("Job Blurbs")
    blurbs_path = os.path.join(ref_dir, "job_blurbs.md")
    
    if os.path.exists(blurbs_path):
        with open(blurbs_path, 'r', encoding='utf-8') as f:
            blurbs_content = f.read()
    else:
        blurbs_content = ""
    
    new_blurbs = st.text_area(
        "Job Blurbs Content",
        value=blurbs_content,
        height=400,
        help="Job blurb examples for different roles. Used to generate customized descriptions."
    )
    
    col1, col2 = st.columns([1, 5])
    with col1:
        if st.button("💾 Save Blurbs", use_container_width=True):
            with open(blurbs_path, 'w', encoding='utf-8') as f:
                f.write(new_blurbs)
            st.success("Job blurbs saved!")
    with col2:
        if st.button("🔄 Reset", key="reset_blurbs"):
            st.rerun()

with tab3:
    st.subheader("Cover Letter Guide")
    cover_path = os.path.join(ref_dir, "cover_letter_guide.txt")
    
    if os.path.exists(cover_path):
        with open(cover_path, 'r', encoding='utf-8') as f:
            cover_content = f.read()
    else:
        cover_content = ""
    
    new_cover = st.text_area(
        "Cover Letter Guide Content",
        value=cover_content,
        height=400,
        help="Your cover letter writing guidelines and examples."
    )
    
    col1, col2 = st.columns([1, 5])
    with col1:
        if st.button("💾 Save Guide", use_container_width=True):
            with open(cover_path, 'w', encoding='utf-8') as f:
                f.write(new_cover)
            st.success("Cover letter guide saved!")
    with col2:
        if st.button("🔄 Reset", key="reset_cover"):
            st.rerun()

with tab4:
    st.subheader("Interview Stories")
    stories_path = os.path.join(ref_dir, "interview_stories.txt")
    
    if os.path.exists(stories_path):
        with open(stories_path, 'r', encoding='utf-8') as f:
            stories_content = f.read()
    else:
        stories_content = ""
    
    new_stories = st.text_area(
        "Interview Stories Content",
        value=stories_content,
        height=400,
        help="Your STAR method stories and interview examples."
    )
    
    col1, col2 = st.columns([1, 5])
    with col1:
        if st.button("💾 Save Stories", use_container_width=True):
            with open(stories_path, 'w', encoding='utf-8') as f:
                f.write(new_stories)
            st.success("Interview stories saved!")
    with col2:
        if st.button("🔄 Reset", key="reset_stories"):
            st.rerun()

# Sidebar info
with st.sidebar:
    st.markdown("### 💡 Tips")
    st.info("""
    **Resume**: Include your full resume with all relevant experience
    
    **Job Blurbs**: Multiple versions of job descriptions for tailoring
    
    **Cover Letter**: Your writing style and formatting preferences
    
    **Interview Stories**: STAR method examples for behavioral questions
    """)
