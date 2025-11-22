import sqlite3
import os
from datetime import datetime
from typing import List, Dict, Optional, Tuple
from contextlib import contextmanager

class JobDatabase:
    def __init__(self, db_path: str = None):
        if db_path is None:
            db_path = os.path.join(os.path.dirname(__file__), "jobagent.db")
        self.db_path = db_path
        self.init_db()
    
    @contextmanager
    def get_connection(self):
        """Context manager for database connections"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Return rows as dictionaries
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()
    
    def init_db(self):
        """Initialize database with schema"""
        schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")
        with open(schema_path, 'r') as f:
            schema = f.read()
        
        with self.get_connection() as conn:
            conn.executescript(schema)
    
    # Job operations
    def add_job(self, url: str, title: str = None, company: str = None, 
                file_path: str = None) -> int:
        """Add a new job and return job_id"""
        with self.get_connection() as conn:
            cursor = conn.execute(
                """INSERT INTO jobs (url, title, company, file_path)
                   VALUES (?, ?, ?, ?)""",
                (url, title, company, file_path)
            )
            return cursor.lastrowid
    
    def get_job_by_url(self, url: str) -> Optional[Dict]:
        """Get job by URL"""
        with self.get_connection() as conn:
            cursor = conn.execute(
                "SELECT * FROM jobs WHERE url = ?", (url,)
            )
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def get_all_jobs(self, filters: Optional[Dict] = None) -> List[Dict]:
        """Get all jobs with optional filters"""
        query = "SELECT * FROM jobs WHERE 1=1"
        params = []
        
        if filters:
            if filters.get('company'):
                query += " AND company = ?"
                params.append(filters['company'])
            if filters.get('status'):
                query += " AND status = ?"
                params.append(filters['status'])
            if filters.get('search'):
                query += " AND (title LIKE ? OR company LIKE ?)"
                search_term = f"%{filters['search']}%"
                params.extend([search_term, search_term])
        
        query += " ORDER BY scraped_date DESC"
        
        with self.get_connection() as conn:
            cursor = conn.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]
    
    def update_job_status(self, job_id: int, status: str):
        """Update job status"""
        with self.get_connection() as conn:
            conn.execute(
                "UPDATE jobs SET status = ? WHERE id = ?",
                (status, job_id)
            )
    
    def update_job_notes(self, job_id: int, notes: str):
        """Update job notes"""
        with self.get_connection() as conn:
            conn.execute(
                "UPDATE jobs SET notes = ? WHERE id = ?",
                (notes, job_id)
            )
    
    def update_job(self, job_id: int, title: str = None, company: str = None):
        """Update job title and/or company"""
        with self.get_connection() as conn:
            updates = []
            params = []
            
            if title is not None:
                updates.append("title = ?")
                params.append(title)
            if company is not None:
                updates.append("company = ?")
                params.append(company)
            
            if updates:
                params.append(job_id)
                query = f"UPDATE jobs SET {', '.join(updates)} WHERE id = ?"
                conn.execute(query, params)
    
    def delete_job(self, job_id: int):
        """Delete a job"""
        with self.get_connection() as conn:
            conn.execute("DELETE FROM jobs WHERE id = ?", (job_id,))
    
    # Analysis operations
    def add_analysis(self, job_id: int, mode: str, content: str) -> int:
        """Add analysis for a job"""
        with self.get_connection() as conn:
            cursor = conn.execute(
                """INSERT INTO analyses (job_id, mode, content)
                   VALUES (?, ?, ?)""",
                (job_id, mode, content)
            )
            return cursor.lastrowid
    
    def get_analyses_for_job(self, job_id: int) -> List[Dict]:
        """Get all analyses for a job"""
        with self.get_connection() as conn:
            cursor = conn.execute(
                """SELECT * FROM analyses 
                   WHERE job_id = ? 
                   ORDER BY created_date DESC""",
                (job_id,)
            )
            return [dict(row) for row in cursor.fetchall()]
    
    # Settings operations
    def get_setting(self, key: str, default: str = None) -> Optional[str]:
        """Get a setting value"""
        with self.get_connection() as conn:
            cursor = conn.execute(
                "SELECT value FROM settings WHERE key = ?", (key,)
            )
            row = cursor.fetchone()
            return row['value'] if row else default
    
    def set_setting(self, key: str, value: str):
        """Set a setting value"""
        with self.get_connection() as conn:
            conn.execute(
                """INSERT OR REPLACE INTO settings (key, value)
                   VALUES (?, ?)""",
                (key, value)
            )
    
    # Stats operations
    def get_stats(self) -> Dict:
        """Get dashboard statistics"""
        with self.get_connection() as conn:
            total = conn.execute("SELECT COUNT(*) as count FROM jobs").fetchone()['count']
            applied = conn.execute(
                "SELECT COUNT(*) as count FROM jobs WHERE status = 'applied'"
            ).fetchone()['count']
            reviewing = conn.execute(
                "SELECT COUNT(*) as count FROM jobs WHERE status IN ('new', 'reviewed')"
            ).fetchone()['count']
            
            return {
                'total': total,
                'applied': applied,
                'reviewing': reviewing,
                'rejected': total - applied - reviewing
            }
    
    def get_companies(self) -> List[str]:
        """Get list of all unique companies"""
        with self.get_connection() as conn:
            cursor = conn.execute(
                "SELECT DISTINCT company FROM jobs WHERE company IS NOT NULL ORDER BY company"
            )
            return [row['company'] for row in cursor.fetchall()]
