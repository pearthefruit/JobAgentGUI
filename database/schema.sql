-- JobAgent GUI Database Schema

CREATE TABLE IF NOT EXISTS jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    url TEXT UNIQUE NOT NULL,
    title TEXT,
    company TEXT,
    scraped_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    status TEXT DEFAULT 'new',  -- 'new', 'reviewed', 'applied', 'rejected'
    file_path TEXT,
    notes TEXT
);

CREATE TABLE IF NOT EXISTS analyses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_id INTEGER NOT NULL,
    mode TEXT NOT NULL,  -- 'applying' or 'interviewing'
    created_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    content TEXT,
    FOREIGN KEY(job_id) REFERENCES jobs(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    value TEXT
);

-- Create indexes for common queries
CREATE INDEX IF NOT EXISTS idx_jobs_company ON jobs(company);
CREATE INDEX IF NOT EXISTS idx_jobs_status ON jobs(status);
CREATE INDEX IF NOT EXISTS idx_jobs_scraped_date ON jobs(scraped_date);
CREATE INDEX IF NOT EXISTS idx_analyses_job_id ON analyses(job_id);
