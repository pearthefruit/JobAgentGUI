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

from database.db import JobDatabase

st.set_page_config(page_title="Database Manager", page_icon="🗄️", layout="wide")

# Initialize database
@st.cache_resource
def get_database():
    return JobDatabase()

db = get_database()

st.title("🗄️ Database Manager")
st.caption("View and edit all job entries")

# Search and filter
col1, col2 = st.columns([3, 1])
with col1:
    search = st.text_input("🔍 Search jobs", placeholder="Search by title or company...")
with col2:
    company_filter = st.selectbox(
        "Filter by company",
        ["All Companies"] + db.get_companies()
    )

# Get jobs with filters
filters = {}
if search:
    filters['search'] = search
if company_filter != "All Companies":
    filters['company'] = company_filter

jobs = db.get_all_jobs(filters)

# Stats
st.markdown(f"**Total Jobs:** {len(jobs)}")
st.markdown("---")

# Job list with inline editing
if jobs:
    for job in jobs:
        with st.expander(f"**{job['company'] or 'Unknown Company'}** - {job['title'] or 'Untitled'}", expanded=False):
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("### Job Details")
                st.markdown(f"**ID:** {job['id']}")
                st.markdown(f"**URL:** [{job['url'][:50]}...]({job['url']})")
                st.markdown(f"**Scraped:** {job['scraped_date']}")
                st.markdown(f"**Status:** {job['status'] or 'new'}")
                
                # Get analyses count
                analyses = db.get_analyses_for_job(job['id'])
                st.markdown(f"**Analyses:** {len(analyses)}")
                for analysis in analyses:
                    st.caption(f"  - {analysis['mode'].title()} ({analysis['created_date'][:10]})")
            
            with col2:
                st.markdown("### Edit Job")
                
                # Create form for editing
                with st.form(key=f"edit_form_{job['id']}"):
                    new_company = st.text_input(
                        "Company",
                        value=job['company'] or '',
                        key=f"company_{job['id']}"
                    )
                    new_title = st.text_input(
                        "Title",
                        value=job['title'] or '',
                        key=f"title_{job['id']}"
                    )
                    new_status = st.selectbox(
                        "Status",
                        ['new', 'reviewed', 'applied', 'rejected'],
                        index=['new', 'reviewed', 'applied', 'rejected'].index(job['status'] or 'new'),
                        key=f"status_{job['id']}"
                    )
                    new_notes = st.text_area(
                        "Notes",
                        value=job['notes'] or '',
                        key=f"notes_{job['id']}"
                    )
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        if st.form_submit_button("💾 Save Changes", use_container_width=True):
                            # Update job
                            if new_company != job.get('company') or new_title != job.get('title'):
                                db.update_job(job['id'], title=new_title, company=new_company)
                            if new_status != job.get('status'):
                                db.update_job_status(job['id'], new_status)
                            if new_notes != job.get('notes'):
                                db.update_job_notes(job['id'], new_notes)
                            
                            st.success("✅ Saved!")
                            st.rerun()
                    
                    with col2:
                        if st.form_submit_button("🗑️ Delete Job", use_container_width=True, type="secondary"):
                            db.delete_job(job['id'])
                            st.success("✅ Deleted!")
                            st.rerun()
else:
    st.info("No jobs found. Try adjusting your filters or analyze some jobs first!")

# Bulk operations
st.markdown("---")
st.markdown("### Bulk Operations")
col1, col2, col3 = st.columns(3)

with col1:
    if st.button("🔄 Fix All 'Unknown' Companies", use_container_width=True):
        st.info("This feature coming soon - will re-extract companies from job descriptions")

with col2:
    if st.button("📊 Export Database to CSV", use_container_width=True):
        import pandas as pd
        df = pd.DataFrame(jobs)
        csv = df.to_csv(index=False)
        st.download_button(
            "📥 Download CSV",
            data=csv,
            file_name="jobagent_database.csv",
            mime="text/csv"
        )

with col3:
    st.caption("Database location:")
    st.code(db.db_path, language="")
