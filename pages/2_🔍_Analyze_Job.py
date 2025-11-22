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
from JobAgent.job_manager import JobManager
from Common.scraper import UniversalScraper
from Common.ai_client import AIClient

st.set_page_config(page_title="Analyze Job", page_icon="🔍", layout="wide")

# Initialize database
@st.cache_resource
def get_database():
    return JobDatabase()

db = get_database()

st.title("🔍 Analyze Job Posting")

# URL Input
url = st.text_input(
    "Job Posting URL",
    placeholder="Paste job URL here, then click 'Analyze Job' button below",
    help="Supports LinkedIn, Greenhouse, Lever, and other job boards"
)

# Mode Selection
mode = st.radio(
    "Analysis Mode",
    options=["Applying", "Interviewing"],
    horizontal=True,
    help="**Applying**: Resume and cover letter focus\n\n**Interviewing**: Prep and strategy focus"
)

# Analyze Button
if st.button("🚀 Analyze Job", type="primary", use_container_width=True):
    if not url:
        st.error("Please enter a job URL")
    else:
        # Progress tracking
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        try:
            # Check cache first
            status_text.text("Checking cache...")
            progress_bar.progress(10)
            
            manager = JobManager()
            job_text = manager.get_job_content(url)
            
            if not job_text:
                # Scrape the job
                status_text.text(f"Scraping {url}...")
                progress_bar.progress(20)
                
                scraper = UniversalScraper(headless=True)
                try:
                    job_text = scraper.get_text_content(url)
                    if job_text:
                        manager.save_job(url, job_text)
                        progress_bar.progress(40)
                finally:
                    scraper.close()
            else:
                status_text.text("Using cached job description...")
                progress_bar.progress(40)
            
            if not job_text:
                st.error("Failed to extract job content from URL")
                progress_bar.empty()
                status_text.empty()
            else:
                # Load references
                status_text.text("Loading reference materials...")
                progress_bar.progress(50)
                
                ref_dir = os.path.join(grandparent_dir, "JobAgent", "references")
                context = ""
                
                files_to_load = ["resume.txt"]
                if mode == "Applying":
                    files_to_load.extend(["cover_letter_guide.txt", "job_blurbs.md"])
                elif mode == "Interviewing":
                    files_to_load.append("interview_stories.txt")
                
                for filename in files_to_load:
                    filepath = os.path.join(ref_dir, filename)
                    if os.path.exists(filepath):
                        with open(filepath, "r", encoding="utf-8") as f:
                            content = f.read()
                            if "PASTE YOUR" not in content and len(content) > 10:
                                context += f"\n\n--- {filename.upper()} ---\n{content}"
                
                use_case = "job_applying" if mode == "Applying" else "job_interviewing"
                ai = AIClient(use_case=use_case)
                
                if mode == "Applying":
                    # TWO-PHASE ANALYSIS FOR APPLYING MODE
                    
                    # Phase 1: Main Analysis (no bullets)
                    status_text.text(f"📊 Phase 1: Analyzing role fit, headline, summary, skills...")
                    progress_bar.progress(60)
                    
                    full_text = f"JOB DESCRIPTION:\n{job_text}\n\nCANDIDATE CONTEXT:{context}"
                    
                    from JobAgent.prompts import APPLYING_PROMPT, BULLET_ANALYSIS_PROMPT
                    analysis_part1 = ai.analyze_text(full_text, APPLYING_PROMPT)
                    
                    # Phase 2: Bullet Analysis  
                    status_text.text(f"🎯 Phase 2: Analyzing ALL resume bullets...")
                    progress_bar.progress(80)
                    
                    bullet_prompt = f"{BULLET_ANALYSIS_PROMPT}\n\nJOB REQUIREMENTS:\n{job_text}\n\nRESUME:\n{context}"
                    analysis_part2 = ai.analyze_text("", bullet_prompt)
                    
                    # Combine both analyses
                    analysis = f"{analysis_part1}\n\n---\n\n## 📝 Work Experience Bullet Analysis\n\n{analysis_part2}"
                    
                else:
                    # SINGLE ANALYSIS FOR INTERVIEWING MODE
                    status_text.text(f"Analyzing with Gemini (Mode: {mode})...")
                    progress_bar.progress(70)
                    
                    full_text = f"JOB DESCRIPTION:\n{job_text}\n\nCANDIDATE CONTEXT:{context}"
                    from JobAgent.prompts import INTERVIEWING_PROMPT
                    analysis = ai.analyze_text(full_text, INTERVIEWING_PROMPT)
                
                progress_bar.progress(90)
                
                # Save to database
                status_text.text("Saving to database...")
                
                try:
                    # Get or create job entry
                    existing_job = db.get_job_by_url(url)
                    company = 'Unknown'  # Initialize for scope
                    
                    if not existing_job:
                        # Get the normalized URL that job_manager uses as key
                        normalized_url = manager._normalize_url(url)
                        
                        # Try both URLs to find the job in history
                        job_entry = None
                        if url in manager.history:
                            job_entry = manager.history[url]
                        elif normalized_url in manager.history:
                            job_entry = manager.history[normalized_url]
                        else:
                            # Reload history and try again
                            manager._load_history()
                            if url in manager.history:
                                job_entry = manager.history[url]
                            elif normalized_url in manager.history:
                                job_entry = manager.history[normalized_url]
                        
                        if job_entry:
                            company = job_entry.get('company', 'Unknown')
                            file_path = job_entry.get('file_path')
                            
                            # Extract title from content if available
                            title = None
                            if file_path and os.path.exists(file_path):
                                try:
                                    with open(file_path, 'r', encoding='utf-8') as f:
                                        content = f.read()
                                    title = manager._extract_job_title_from_content(content)
                                except Exception as e:
                                    print(f"Error extracting title: {e}")
                        else:
                            st.warning(f"Job not found in history. URL: {url}, Normalized: {normalized_url}")
                            company = 'Unknown'
                            file_path = None
                            title = None
                        
                        job_id = db.add_job(
                            url=url,
                            title=title,
                            company=company,
                            file_path=file_path
                        )
                        print(f"✅ Saved job to database: ID={job_id}, Company={company}")
                    else:
                        job_id = existing_job['id']
                        company = existing_job.get('company', 'Unknown')
                        print(f"Job already exists in database: ID={job_id}")
                    
                    # Save analysis
                    analysis_id = db.add_analysis(job_id, mode.lower(), analysis)
                    print(f"✅ Saved analysis to database: ID={analysis_id}")
                    
                except Exception as e:
                    st.error(f"Database save error: {str(e)}")
                    print(f"❌ Database save error: {e}")
                    import traceback
                    traceback.print_exc()
                
                progress_bar.progress(100)
                status_text.text("✅ Analysis complete!")
                
                # Show save confirmation
                st.success(f"✅ Saved to database: {company}")
                
                # Display results
                st.success("Analysis complete! 🎉")
                st.markdown("---")
                st.markdown(analysis)
                
                # Export options
                st.markdown("---")
                col1, col2 = st.columns(2)
                with col1:
                    st.download_button(
                        "📥 Download as Markdown",
                        data=analysis,
                        file_name=f"job_analysis_{mode.lower()}.md",
                        mime="text/markdown"
                    )
                with col2:
                    if st.button("📋 Copy to Clipboard"):
                        st.code(analysis, language="markdown")
                        st.info("Use your browser's copy function to copy the analysis above")
                
        except Exception as e:
            st.error(f"Error during analysis: {str(e)}")
            progress_bar.empty()
            status_text.empty()

# Sidebar with recent analyses
with st.sidebar:
    st.markdown("### Recent Analyses")
    recent_jobs = db.get_all_jobs()[:5]
    if recent_jobs:
        for job in recent_jobs:
            # Get first analysis to show mode
            analyses = db.get_analyses_for_job(job['id'])
            mode_text = analyses[0]['mode'].title() if analyses else "Analysis"
            
            st.markdown(f"**{job['company'] or 'Unknown'}**")
            st.caption(f"{mode_text} • {job['scraped_date'][:10]}")
            
            if st.button("📊 View", key=f"sidebar_view_{job['id']}", use_container_width=True):
                # Set session state to auto-expand this job on dashboard
                st.session_state['auto_expand_job_id'] = job['id']
                st.session_state['auto_expand_company'] = job['company'] or 'Unknown Company'
                st.switch_page("pages/1_📋_Dashboard.py")
            
            st.markdown("---")
    else:
        st.info("No analyses yet")
