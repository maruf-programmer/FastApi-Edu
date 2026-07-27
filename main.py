import os
import datetime
from fastapi import FastAPI, Request, Form, Depends, HTTPException, status
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import aiosqlite

from database import DB_PATH, init_db
from auth import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user,
    require_auth
)

app = FastAPI(title="EduPlatform - Asynchronous Learning & Freelancing")

# Serve static files and templates
os.makedirs("static/css", exist_ok=True)
os.makedirs("static/js", exist_ok=True)
os.makedirs("templates", exist_ok=True)

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Startup database initialization
@app.on_event("startup")
async def startup_event():
    await init_db()

# --- Page Routers (HTML Views) ---

@app.get("/", response_class=HTMLResponse)
async def home_page(request: Request, user=Depends(get_current_user)):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        
        # Get count stats
        async with db.execute("SELECT COUNT(*) FROM courses") as c:
            total_courses = (await c.fetchone())[0]
        async with db.execute("SELECT COUNT(*) FROM resumes") as r:
            total_resumes = (await r.fetchone())[0]
        async with db.execute("SELECT COUNT(*) FROM jobs") as j:
            total_jobs = (await j.fetchone())[0]
        async with db.execute("SELECT COUNT(*) FROM users") as u:
            total_users = (await u.fetchone())[0]
            
        stats = {
            "total_courses": total_courses,
            "total_resumes": total_resumes,
            "total_jobs": total_jobs,
            "total_users": total_users
        }
        
        # Fetch featured courses (limit 6)
        query = """
            SELECT c.id, c.title, c.description, c.price, c.video_url, u.username as teacher_name 
            FROM courses c 
            JOIN users u ON c.teacher_id = u.id 
            LIMIT 6
        """
        async with db.execute(query) as cursor:
            courses_raw = await cursor.fetchall()
            
        # Determine enrollment status if user is student
        purchased_ids = set()
        if user and user["role"] == "student":
            async with db.execute("SELECT course_id FROM enrollments WHERE student_id = ?", (user["id"],)) as c_cursor:
                purchased_ids = {row[0] for row in await c_cursor.fetchall()}
                
        featured_courses = []
        for course in courses_raw:
            c_dict = dict(course)
            c_dict["is_purchased"] = course["id"] in purchased_ids
            featured_courses.append(c_dict)

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "request": request,
            "user": user,
            "active_page": "home",
            "stats": stats,
            "featured_courses": featured_courses
        }
    )

@app.get("/courses", response_class=HTMLResponse)
async def courses_page(request: Request, user=Depends(get_current_user)):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        query = """
            SELECT c.id, c.title, c.description, c.price, c.video_url, u.username as teacher_name 
            FROM courses c 
            JOIN users u ON c.teacher_id = u.id
        """
        async with db.execute(query) as cursor:
            courses_raw = await cursor.fetchall()
            
        purchased_ids = set()
        if user and user["role"] == "student":
            async with db.execute("SELECT course_id FROM enrollments WHERE student_id = ?", (user["id"],)) as c_cursor:
                purchased_ids = {row[0] for row in await c_cursor.fetchall()}
                
        courses = []
        for c in courses_raw:
            c_dict = dict(c)
            c_dict["is_purchased"] = c["id"] in purchased_ids
            courses.append(c_dict)
            
    return templates.TemplateResponse(
        request=request,
        name="courses.html",
        context={
            "request": request,
            "user": user,
            "active_page": "courses",
            "courses": courses
        }
    )

@app.get("/freelance", response_class=HTMLResponse)
async def freelance_page(request: Request, user=Depends(get_current_user)):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        
        # Load resumes
        resumes_query = """
            SELECT r.id, r.title, r.description, r.hourly_rate, r.skills, r.created_at, u.username as freelancer_name 
            FROM resumes r 
            JOIN users u ON r.freelancer_id = u.id
            ORDER BY r.created_at DESC
        """
        async with db.execute(resumes_query) as cursor:
            resumes = await cursor.fetchall()
            
        # Load jobs
        jobs_query = """
            SELECT j.id, j.title, j.description, j.budget, j.created_at, u.username as employer_name 
            FROM jobs j 
            JOIN users u ON j.employer_id = u.id
            ORDER BY j.created_at DESC
        """
        async with db.execute(jobs_query) as cursor:
            jobs = await cursor.fetchall()

    return templates.TemplateResponse(
        request=request,
        name="freelance.html",
        context={
            "request": request,
            "user": user,
            "active_page": "freelance",
            "resumes": [dict(r) for r in resumes],
            "jobs": [dict(j) for j in jobs]
        }
    )

@app.get("/profile", response_class=HTMLResponse)
async def profile_page(request: Request, user=Depends(get_current_user), success: str = None, error: str = None):
    if not user:
        return RedirectResponse(url="/login", status_code=303)
        
    purchased_courses = []
    created_courses = []
    total_earnings = 0.0
    my_resume = None
    my_jobs = []
    
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        
        if user["role"] == "student":
            # Load purchased courses
            query = """
                SELECT c.id, c.title, c.description, c.price, c.video_url, e.purchased_at 
                FROM enrollments e 
                JOIN courses c ON e.course_id = c.id 
                WHERE e.student_id = ?
            """
            async with db.execute(query, (user["id"],)) as cursor:
                purchased_courses = [dict(row) for row in await cursor.fetchall()]
                
        elif user["role"] == "teacher":
            # Load courses created by the teacher, and get number of sales
            query = """
                SELECT c.id, c.title, c.price, COUNT(e.id) as sales_count 
                FROM courses c 
                LEFT JOIN enrollments e ON c.id = e.course_id 
                WHERE c.teacher_id = ? 
                GROUP BY c.id
            """
            async with db.execute(query, (user["id"],)) as cursor:
                created_courses = [dict(row) for row in await cursor.fetchall()]
                
            # Teacher's earnings correspond to their current balance
            total_earnings = user["balance"]
            
        elif user["role"] == "freelancer":
            # Load freelancer's resume if it exists
            async with db.execute("SELECT * FROM resumes WHERE freelancer_id = ?", (user["id"],)) as cursor:
                row = await cursor.fetchone()
                if row:
                    my_resume = dict(row)
                    
            # Load freelancer's posted jobs
            async with db.execute("SELECT * FROM jobs WHERE employer_id = ? ORDER BY created_at DESC", (user["id"],)) as cursor:
                my_jobs = [dict(row) for row in await cursor.fetchall()]

    return templates.TemplateResponse(
        request=request,
        name="profile.html",
        context={
            "request": request,
            "user": user,
            "active_page": "profile",
            "purchased_courses": purchased_courses,
            "created_courses": created_courses,
            "total_earnings": total_earnings,
            "my_resume": my_resume,
            "my_jobs": my_jobs,
            "success": success,
            "error": error
        }
    )

@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request, user=Depends(get_current_user), error: str = None, msg: str = None, tab: str = None):
    if user:
        return RedirectResponse(url="/profile", status_code=303)
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={
            "request": request,
            "user": None,
            "active_page": "login",
            "error": error,
            "msg": msg,
            "register_active": tab == "register"
        }
    )


# --- API / Action Endpoints ---

# Auth action: Register
@app.post("/api/auth/register")
async def api_register(
    username: str = Form(...),
    password: str = Form(...),
    role: str = Form(...)
):
    if len(username) < 3 or len(password) < 6:
        return RedirectResponse(
            url="/login?tab=register&error=Username kamida 3 belgi, parol kamida 6 belgi bo'lishi lozim.",
            status_code=303
        )
        
    async with aiosqlite.connect(DB_PATH) as db:
        # Check if user already exists
        async with db.execute("SELECT id FROM users WHERE username = ?", (username,)) as cursor:
            existing = await cursor.fetchone()
            if existing:
                return RedirectResponse(
                    url="/login?tab=register&error=Ushbu username band. Boshqa kiriting.",
                    status_code=303
                )
        
        # Save user details
        pwd_hash = hash_password(password)
        await db.execute(
            "INSERT INTO users (username, password_hash, role, balance) VALUES (?, ?, ?, ?)",
            (username, pwd_hash, role, 0.0)
        )
        await db.commit()
        
    # Auto-login after registration by creating access token
    token = create_access_token(data={"sub": username})
    response = RedirectResponse(url="/profile?success=Muvaffaqiyatli ro'yxatdan o'tdingiz!", status_code=303)
    response.set_cookie(key="access_token", value=f"Bearer {token}", httponly=True, max_age=86400)
    return response

# Auth action: Login
@app.post("/api/auth/login")
async def api_login(
    username: str = Form(...),
    password: str = Form(...)
):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM users WHERE username = ?", (username,)) as cursor:
            user = await cursor.fetchone()
            
    if not user or not verify_password(password, user["password_hash"]):
        return RedirectResponse(
            url="/login?error=Username yoki parol noto'g'ri kiritildi.",
            status_code=303
        )
        
    # Create token and set cookie
    token = create_access_token(data={"sub": username})
    response = RedirectResponse(url="/profile", status_code=303)
    response.set_cookie(key="access_token", value=f"Bearer {token}", httponly=True, max_age=86400)
    return response

# Auth action: Logout
@app.get("/api/auth/logout")
async def api_logout():
    response = RedirectResponse(url="/", status_code=303)
    response.delete_cookie("access_token")
    return response

# Courses action: Create course
@app.post("/api/courses")
async def api_create_course(
    title: str = Form(...),
    description: str = Form(...),
    price: float = Form(...),
    video_url: str = Form(...),
    user=Depends(require_auth)
):
    if user["role"] != "teacher":
        raise HTTPException(status_code=403, detail="Ruxsat berilmagan. Faqat o'qituvchilar kurs qo'sha oladi.")
        
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO courses (title, description, price, teacher_id, video_url) VALUES (?, ?, ?, ?, ?)",
            (title, description, price, user["id"], video_url)
        )
        await db.commit()
        
    return RedirectResponse(url="/profile?success=Yangi kurs muvaffaqiyatli e'lon qilindi!", status_code=303)

# Courses action: Purchase course
@app.post("/api/courses/{course_id}/purchase")
async def api_purchase_course(course_id: int, user=Depends(require_auth)):
    if user["role"] != "student":
        return JSONResponse(status_code=400, content={"detail": "Faqat o'quvchilar kurs sotib olishi mumkin."})
        
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        
        # Get course details
        async with db.execute("SELECT * FROM courses WHERE id = ?", (course_id,)) as cursor:
            course = await cursor.fetchone()
            if not course:
                return JSONResponse(status_code=404, content={"detail": "Kurs topilmadi."})
                
        # Check if already purchased
        async with db.execute("SELECT id FROM enrollments WHERE student_id = ? AND course_id = ?", (user["id"], course_id)) as cursor:
            exists = await cursor.fetchone()
            if exists:
                return JSONResponse(status_code=400, content={"detail": "Kurs allaqachon sotib olingan."})
                
        # Validate student balance
        if user["balance"] < course["price"]:
            return JSONResponse(status_code=400, content={"detail": "Balansingizda yetarli mablag' yo'q."})
            
        # Deduct balance from student
        await db.execute("UPDATE users SET balance = balance - ? WHERE id = ?", (course["price"], user["id"]))
        
        # Add balance to teacher (sales earnings)
        await db.execute("UPDATE users SET balance = balance + ? WHERE id = ?", (course["price"], course["teacher_id"]))
        
        # Record enrollment
        now_str = datetime.datetime.now().isoformat()
        await db.execute(
            "INSERT INTO enrollments (student_id, course_id, purchased_at) VALUES (?, ?, ?)",
            (user["id"], course_id, now_str)
        )
        await db.commit()
        
    return {"status": "success"}

# Freelance action: Create/Update Resume
@app.post("/api/freelance/resumes")
async def api_post_resume(
    title: str = Form(...),
    skills: str = Form(...),
    hourly_rate: float = Form(...),
    description: str = Form(...),
    user=Depends(require_auth)
):
    if user["role"] != "freelancer":
        raise HTTPException(status_code=403, detail="Ruxsat berilmagan.")
        
    now_str = datetime.datetime.now().isoformat()
    async with aiosqlite.connect(DB_PATH) as db:
        # Check if exists
        async with db.execute("SELECT id FROM resumes WHERE freelancer_id = ?", (user["id"],)) as cursor:
            exists = await cursor.fetchone()
            
        if exists:
            await db.execute(
                "UPDATE resumes SET title = ?, skills = ?, hourly_rate = ?, description = ?, created_at = ? WHERE freelancer_id = ?",
                (title, skills, hourly_rate, description, now_str, user["id"])
            )
        else:
            await db.execute(
                "INSERT INTO resumes (freelancer_id, title, skills, hourly_rate, description, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (user["id"], title, skills, hourly_rate, description, now_str)
            )
        await db.commit()
        
    return RedirectResponse(url="/profile?success=Rezume muvaffaqiyatli saqlandi!", status_code=303)

# Freelance action: Create Job vacancy
@app.post("/api/freelance/jobs")
async def api_post_job(
    title: str = Form(...),
    budget: float = Form(...),
    description: str = Form(...),
    user=Depends(require_auth)
):
    if user["role"] != "freelancer":
        raise HTTPException(status_code=403, detail="Ruxsat berilmagan.")
        
    now_str = datetime.datetime.now().isoformat()
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO jobs (title, description, budget, employer_id, created_at) VALUES (?, ?, ?, ?, ?)",
            (title, description, budget, user["id"], now_str)
        )
        await db.commit()
        
    return RedirectResponse(url="/profile?success=Vakansiya muvaffaqiyatli e'lon qilindi!", status_code=303)

# Billing action: Deposit balance
@app.post("/api/billing/deposit")
async def api_deposit_balance(
    amount: float = Form(...),
    user=Depends(require_auth)
):
    if user["role"] != "student":
        raise HTTPException(status_code=400, detail="Faqat o'quvchilar hisobni to'ldira oladi.")
        
    if amount < 1000:
        return RedirectResponse(url="/profile?error=Minimal to'ldirish miqdori 1000 so'm.", status_code=303)
        
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET balance = balance + ? WHERE id = ?", (amount, user["id"]))
        await db.commit()
        
    return RedirectResponse(url="/profile?success=Hisobingiz muvaffaqiyatli to'ldirildi!", status_code=303)
