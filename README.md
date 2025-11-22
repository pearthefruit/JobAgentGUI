# JobAgent GUI

AI-powered job application assistant with a Streamlit GUI interface.

## Features

- 🔍 **Job Analysis**: Scrape and analyze job postings from any job board
- 📝 **Resume Tailoring**: Get AI-powered suggestions to customize your resume
- 📊 **Job Tracking**: Manage all your job applications with status tracking
- 📄 **Reference Management**: Edit your resume, job blurbs, and cover letters
- 💾 **Database Storage**: SQLite database for efficient job management
- 🔄 **Obsidian Integration**: Seamlessly integrates with your Obsidian vault

## Installation

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up API Keys**:
   - Get your Google Gemini API keys
   - Configure them in the Settings page or via environment variables

3. **Run the App**:
   ```bash
   streamlit run app.py
   ```

## Project Structure

```
JobAgentGUI/
├── app.py                      # Main entry point
├── requirements.txt            # Dependencies
├── database/
│   ├── db.py                  # Database service layer
│   ├── schema.sql             # Database schema
│   └── jobagent.db            # SQLite database (created on first run)
├── pages/
│   ├── 1_📋_Dashboard.py      # Job list and management
│   ├── 2_🔍_Analyze_Job.py    # Job analysis interface
│   ├── 3_📄_References.py     # Reference document editor
│   └── 4_⚙️_Settings.py       # Configuration and settings
├── components/                 # Reusable UI components (future)
└── utils/                      # Utility functions (future)
```

## Usage

### Analyzing a Job

1. Navigate to **🔍 Analyze Job**
2. Paste the job posting URL
3. Select mode (Applying or Interviewing)
4. Click **Analyze**
5. View AI-generated analysis

### Managing Jobs

1. Go to **📋 Dashboard**
2. View all analyzed jobs
3. Filter by company, status, or search term
4. Update job status
5. Export to CSV/Excel

### Editing References

1. Open **📄 References**
2. Select a tab (Resume, Job Blurbs, etc.)
3. Edit the content
4. Click **Save**

### Configuration

1. Access **⚙️ Settings**
2. Configure API keys
3. Set model preferences
4. Configure Obsidian integration

## CLI Integration

The GUI shares the same reference documents and code with the CLI version (`JobAgent`). You can use both interchangeably:

- **CLI**: `python analyze_job.py` (in JobAgent folder)
- **GUI**: `streamlit run app.py` (in JobAgentGUI folder)

## Database

Jobs and analyses are stored in an SQLite database (`database/jobagent.db`). The database includes:

- **jobs**: URL, title, company, status, notes
- **analyses**: Job analyses with mode and timestamp
- **settings**: User preferences and API keys

## Troubleshooting

### Import Errors
- Ensure you're running from the JobAgentGUI directory
- Check that JobAgent and Common folders are in the parent directory

### API Key Issues
- Verify your Gemini API key is valid
- Check the Settings page for proper configuration

### Database Errors
- Delete `database/jobagent.db` to reset the database
- The schema will be recreated automatically

## Future Enhancements

- Batch job analysis
- Analytics dashboard with charts
- Browser extension integration
- Email notifications
- Mobile responsive design

## License

Private project - All rights reserved
