import streamlit as st
import sys
import os
from pathlib import Path

# Add parent directory to path
parent_dir = str(Path(__file__).parent.parent)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from database.db import JobDatabase

st.set_page_config(page_title="Settings", page_icon="⚙️", layout="wide")

# Initialize database
@st.cache_resource
def get_database():
    return JobDatabase()

db = get_database()

st.title("⚙️ Settings")

# API Keys Section
st.subheader("🔑 API Keys")
st.markdown("Configure your Google Gemini API keys for different use cases.")

col1, col2 = st.columns(2)

with col1:
    applying_key = st.text_input(
        "Job Applying API Key",
        value=db.get_setting("api_key_job_applying", ""),
        type="password",
        help="API key used for resume/cover letter analysis"
    )
    
    if st.button("Save Applying Key"):
        db.set_setting("api_key_job_applying", applying_key)
        st.success("Applying API key saved!")

with col2:
    interviewing_key = st.text_input(
        "Job Interviewing API Key",
        value=db.get_setting("api_key_job_interviewing", ""),
        type="password",
        help="API key used for interview prep analysis"
    )
    
    if st.button("Save Interviewing Key"):
        db.set_setting("api_key_job_interviewing", interviewing_key)
        st.success("Interviewing API key saved!")

st.markdown("---")

# Model Selection
st.subheader("🤖 Model Selection")

models = ["gemini-3-pro-preview", "gemini-2.5-pro", "gemini-2.0-flash"]

col1, col2, col3 = st.columns(3)

with col1:
    primary_model = st.selectbox(
        "Primary Model",
        models,
        index=0,
        help="First model to try"
    )

with col2:
    fallback1_model = st.selectbox(
        "Fallback 1",
        models,
        index=1,
        help="Second model if primary fails"
    )

with col3:
    fallback2_model = st.selectbox(
        "Fallback 2",
        models,
        index=2,
        help="Third model if others fail"
    )

if st.button("Save Model Settings"):
    db.set_setting("primary_model", primary_model)
    db.set_setting("fallback1_model", fallback1_model)
    db.set_setting("fallback2_model", fallback2_model)
    st.success("Model settings saved!")

st.markdown("---")

# Obsidian Integration
st.subheader("📓 Obsidian Integration")

obsidian_path = st.text_input(
    "Obsidian Vault Path",
    value=db.get_setting("obsidian_vault_path", ""),
    help="Path to your Obsidian vault for job storage"
)

if st.button("Save Obsidian Path"):
    db.set_setting("obsidian_vault_path", obsidian_path)
    st.success("Obsidian path saved!")

st.markdown("---")

# Cache Management
st.subheader("🗄️ Cache Management")

stats = db.get_stats()
st.metric("Cached Jobs", stats['total'])

col1, col2 = st.columns(2)

with col1:
    if st.button("🗑️ Clear All Cache", type="secondary"):
        if st.button("⚠️ Confirm Clear All"):
            # This would delete all jobs from database
            st.warning("This feature is disabled to prevent accidental data loss")
            # Implement actual clearing if needed

with col2:
    if st.button("🔄 Refresh Statistics"):
        st.rerun()

st.markdown("---")

# About
st.subheader("ℹ️ About JobAgent")

st.markdown("""
**Version**: 1.0.0  
**Created with**: Streamlit + Google Gemini  
**Repository**: *Private*

### Features
- AI-powered job analysis
- Resume tailoring suggestions
- Interview preparation
- Multi-platform job board support
- Obsidian integration

### Support
For issues or feature requests, please contact the developer.
""")

# Sidebar with quick links
with st.sidebar:
    st.markdown("### Quick Links")
    st.markdown("[📋 Dashboard](Dashboard)")
    st.markdown("[🔍 Analyze Job](Analyze_Job)")
    st.markdown("[📄 References](References)")
    
    st.markdown("---")
    st.markdown("### Database Info")
    st.caption(f"Database: {db.db_path}")
    st.caption(f"Jobs: {stats['total']}")
