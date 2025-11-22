import streamlit as st
import sys
import os
from pathlib import Path
from collections import defaultdict

# Add parent directory to path
parent_dir = str(Path(__file__).parent.parent)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from database.db import JobDatabase

st.set_page_config(page_title="Dashboard", page_icon="📋", layout="wide")

# Initialize database
@st.cache_resource
def get_database():
    return JobDatabase()

db = get_database()

st.title("📋 Job Dashboard")

# Stats row
stats = db.get_stats()
col1, col2 = st.columns(2)

with col1:
    st.metric("Total Jobs Analyzed", stats['total'])
with col2:
    st.metric("Unique Companies", len(db.get_companies()))

st.markdown("---")

# Get all jobs
jobs = db.get_all_jobs()

if jobs:
    # Group jobs by company
    jobs_by_company = defaultdict(list)
    for job in jobs:
        company = job['company'] or 'Unknown Company'
        jobs_by_company[company].append(job)
    
    # Sort companies alphabetically
    sorted_companies = sorted(jobs_by_company.keys())
    
    st.markdown(f"### {len(sorted_companies)} Companies")
    
    # Check if we should auto-expand a specific job
    auto_expand_job_id = st.session_state.get('auto_expand_job_id', None)
    auto_expand_company = st.session_state.get('auto_expand_company', None)
    
    if auto_expand_job_id:
        # Set it to show and clear the flags
        st.session_state[f'show_{auto_expand_job_id}'] = True
        st.session_state['auto_expand_job_id'] = None
    
    # Display each company with its jobs
    for company in sorted_companies:
        company_jobs = jobs_by_company[company]
        
        # Auto-expand this company if it matches the one we want to show
        should_expand = (company == auto_expand_company)
        if should_expand:
            st.session_state['auto_expand_company'] = None  # Clear the flag
        
        # Company header with expandable section
        with st.expander(f"🏢 **{company}** ({len(company_jobs)} job{'' if len(company_jobs) == 1 else 's'})", expanded=should_expand):
            
            # List jobs for this company
            for job in company_jobs:
                col1, col2, col3 = st.columns([3, 1, 1])
                
                with col1:
                    st.markdown(f"**Job analyzed:** {job['scraped_date'][:10]}")
                    if job['notes']:
                        st.caption(f"📝 {job['notes']}")
                
                with col2:
                    # View analyses
                    analyses = db.get_analyses_for_job(job['id'])
                    if analyses:
                        if st.button(f"📊 View Analysis ({len(analyses)})", key=f"view_{job['id']}", use_container_width=True):
                            st.session_state[f'show_{job['id']}'] = not st.session_state.get(f'show_{job['id']}', False)
                
                with col3:
                    # Delete job
                    if st.button("🗑️ Delete", key=f"del_{job['id']}", use_container_width=True):
                        db.delete_job(job['id'])
                        st.rerun()
                
                # Show analysis if toggled
                if st.session_state.get(f'show_{job['id']}', False):
                    analyses = db.get_analyses_for_job(job['id'])
                    for idx, analysis in enumerate(analyses):
                        st.markdown("---")
                        st.markdown(f"**{analysis['mode'].title()} Mode** - {analysis['created_date'][:10]}")
                        st.markdown(analysis['content'])
                
                st.markdown("---")

else:
    st.info("No jobs analyzed yet. Head to the 'Analyze Job' page to get started!")
