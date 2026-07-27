import aiosqlite
import os

DB_PATH = "database.db"

async def get_db():
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        yield db

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        # Create users table
        await db.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL,
            balance REAL DEFAULT 0.0
        )
        """)
        
        # Create courses table
        await db.execute("""
        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            price REAL DEFAULT 0.0,
            teacher_id INTEGER NOT NULL,
            video_url TEXT NOT NULL,
            FOREIGN KEY (teacher_id) REFERENCES users (id)
        )
        """)
        
        # Create enrollments table
        await db.execute("""
        CREATE TABLE IF NOT EXISTS enrollments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            course_id INTEGER NOT NULL,
            purchased_at TEXT NOT NULL,
            FOREIGN KEY (student_id) REFERENCES users (id),
            FOREIGN KEY (course_id) REFERENCES courses (id)
        )
        """)
        
        # Create jobs table (vacancies created by employers/freelancers)
        await db.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            budget REAL NOT NULL,
            employer_id INTEGER NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (employer_id) REFERENCES users (id)
        )
        """)
        
        # Create resumes table (resumes/advertising created by freelancers)
        await db.execute("""
        CREATE TABLE IF NOT EXISTS resumes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            freelancer_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            hourly_rate REAL NOT NULL,
            skills TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (freelancer_id) REFERENCES users (id)
        )
        """)
        
        await db.commit()
