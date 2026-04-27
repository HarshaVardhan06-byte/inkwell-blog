# ✒️ Inkwell — Full-Stack Blog Platform

A production-quality blog platform built with **FastAPI + PostgreSQL + Vanilla JS**.
Dark-themed, responsive, JWT-authenticated. Resume-worthy.

---

## 📁 Folder Structure

```
inkwell/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── auth.py           # Signup / Login / Me
│   │   │   ├── blogs.py          # CRUD + Search + Upload
│   │   │   └── interactions.py   # Likes / Comments / Bookmarks / Analytics
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   ├── config.py         # Settings from .env
│   │   │   ├── database.py       # SQLAlchemy engine + session
│   │   │   └── security.py       # JWT + password hashing
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── user.py
│   │   │   ├── blog.py
│   │   │   └── interactions.py   # Like, Comment, Bookmark, RecentlyViewed
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   ├── user.py
│   │   │   └── blog.py
│   │   ├── utils/
│   │   │   ├── __init__.py
│   │   │   └── helpers.py        # Slug, read-time, excerpt generators
│   │   └── main.py               # FastAPI app entry point
│   ├── .env.example
│   ├── requirements.txt
│   └── render.yaml
│
└── frontend/
    ├── assets/
    │   ├── css/
    │   │   └── global.css        # Full dark-theme design system
    │   └── js/
    │       └── api.js            # API client + Auth + helpers
    ├── pages/
    │   ├── home.html             # Main feed, trending, sidebar
    │   ├── login.html            # Glassmorphism login
    │   ├── signup.html           # Signup with password strength
    │   ├── create.html           # Rich blog editor
    │   ├── blog.html             # Full blog detail + comments
    │   ├── profile.html          # Dashboard + analytics
    │   └── contact.html          # Contact form
    └── vercel.json
```

---

## 🖥️ VS Code Setup (Step-by-Step)

### STEP 1 — Install Required Software

Install these first (skip what you already have):

| Tool | Download |
|------|----------|
| Python 3.11+ | https://python.org/downloads |
| PostgreSQL 15+ | https://postgresql.org/download |
| Node.js 18+ | https://nodejs.org (needed for Vercel CLI) |
| Git | https://git-scm.com |
| VS Code | https://code.visualstudio.com |

### STEP 2 — Install VS Code Extensions

Open VS Code → Extensions (Ctrl+Shift+X) → Search and install:

- **Python** (Microsoft) — Python language support
- **Pylance** (Microsoft) — Python intellisense
- **REST Client** (Huachao Mao) — Test API endpoints in VS Code
- **Live Server** (Ritwick Dey) — Serve frontend with hot reload
- **SQLTools** (Matheus Teixeira) — PostgreSQL GUI in VS Code
- **SQLTools PostgreSQL Driver** — connects SQLTools to Postgres
- **GitLens** (GitKraken) — Better git history
- **Thunder Client** *(optional)* — API testing like Postman

### STEP 3 — Open Project in VS Code

```bash
# Clone or copy your project, then:
code /path/to/inkwell
```
Or: File → Open Folder → select the `inkwell` folder.

You should see both `backend/` and `frontend/` in the Explorer panel.

### STEP 4 — Create PostgreSQL Database

Open a terminal (Ctrl+`) in VS Code:

```bash
# On macOS/Linux
psql -U postgres

# On Windows (run as admin in PowerShell)
psql -U postgres
```

Inside psql shell:
```sql
CREATE DATABASE inkwell_db;
CREATE USER inkwell_user WITH PASSWORD 'inkwell_pass';
GRANT ALL PRIVILEGES ON DATABASE inkwell_db TO inkwell_user;
\q
```

### STEP 5 — Configure Backend Environment

```bash
cd backend
cp .env.example .env
```

Open `.env` in VS Code and fill in:

```env
DATABASE_URL=postgresql://inkwell_user:inkwell_pass@localhost:5432/inkwell_db
SECRET_KEY=my-super-secret-key-please-change-this-32chars
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=10080
CORS_ORIGINS=http://localhost:5500,http://127.0.0.1:5500
UPLOAD_DIR=uploads
MAX_FILE_SIZE=5242880
```

> **SECRET_KEY tip:** Generate a secure one with:
> ```bash
> python -c "import secrets; print(secrets.token_hex(32))"
> ```

### STEP 6 — Set Up Python Virtual Environment

In VS Code terminal:

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate it
# macOS / Linux:
source venv/bin/activate
# Windows:
venv\Scripts\activate

# You should see (venv) in your terminal prompt now

# Install all dependencies
pip install -r requirements.txt
```

### STEP 7 — Select Python Interpreter in VS Code

- Press `Ctrl+Shift+P` → type **"Python: Select Interpreter"**
- Choose the one inside `backend/venv/` (e.g., `./venv/bin/python`)

### STEP 8 — Run the Backend Server

```bash
# Make sure you're in /backend with venv activated
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

✅ Visit: http://127.0.0.1:8000
✅ API Docs: http://127.0.0.1:8000/docs

The database tables are created **automatically** on first run.

### STEP 9 — Configure Frontend API URL

Open `frontend/assets/js/api.js` — the top line:

```js
const API_BASE = window.INKWELL_API || "http://127.0.0.1:8000";
```

This already points to your local backend. ✅ No change needed for local dev.

### STEP 10 — Run the Frontend with Live Server

1. In VS Code Explorer, right-click `frontend/pages/home.html`
2. Select **"Open with Live Server"**
3. Your browser opens at `http://127.0.0.1:5500/pages/home.html`

OR install the Live Server extension and click **"Go Live"** in the bottom status bar.

---

## ✅ Test the Full Flow

1. Go to `http://127.0.0.1:5500/pages/home.html`
2. Click **Sign up** → create an account
3. Click **Write** → create your first blog post
4. Go back to **Home** → see your post in the feed
5. Click the post → read full article, like it, comment
6. Visit **Profile** → see analytics

---

## 🗄️ Verify Database (SQLTools in VS Code)

1. Click the SQLTools icon in the left sidebar (cylinder icon)
2. Click "Add New Connection" → PostgreSQL
3. Fill in:
   - Host: `localhost`
   - Port: `5432`
   - Database: `inkwell_db`
   - Username: `inkwell_user`
   - Password: `inkwell_pass`
4. Connect → run: `SELECT * FROM users;`

---

## 🧪 Test API Endpoints (REST Client)

Create a file `backend/test.http`:

```http
### Signup
POST http://127.0.0.1:8000/auth/signup
Content-Type: application/json

{
  "username": "testuser",
  "email": "test@example.com",
  "password": "password123",
  "full_name": "Test User"
}

### Login
POST http://127.0.0.1:8000/auth/login
Content-Type: application/json

{
  "email": "test@example.com",
  "password": "password123"
}

### Get Blogs
GET http://127.0.0.1:8000/blogs

### Create Blog (replace TOKEN)
POST http://127.0.0.1:8000/blogs
Content-Type: application/json
Authorization: Bearer TOKEN_HERE

{
  "title": "My First Blog Post About Technology",
  "content": "This is a detailed blog post content with more than 50 characters written here.",
  "category": "Technology",
  "tags": "tech,coding"
}
```

Click **"Send Request"** above each block (REST Client extension).

---

## 🚀 Deploy to Render (Backend)

### Step 1 — Push to GitHub

```bash
cd inkwell
git init
git add .
git commit -m "Initial commit: Inkwell blog platform"
git remote add origin https://github.com/YOUR_USERNAME/inkwell.git
git push -u origin main
```

### Step 2 — Create Render Account

Go to https://render.com → Sign up (free tier available)

### Step 3 — Create PostgreSQL Database on Render

1. Dashboard → **New** → **PostgreSQL**
2. Name: `inkwell-db`
3. Plan: **Free**
4. Click **Create Database**
5. Copy the **Internal Database URL** (starts with `postgresql://`)

### Step 4 — Create Web Service on Render

1. Dashboard → **New** → **Web Service**
2. Connect your GitHub repo
3. Set root directory: `backend`
4. Configure:
   - **Runtime:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

### Step 5 — Set Environment Variables on Render

In the web service → **Environment** tab → Add:

| Key | Value |
|-----|-------|
| `DATABASE_URL` | (paste Internal DB URL from Step 3) |
| `SECRET_KEY` | (run `python -c "import secrets; print(secrets.token_hex(32))"`) |
| `ALGORITHM` | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `10080` |
| `CORS_ORIGINS` | `https://your-app.vercel.app` |

### Step 6 — Deploy

Click **Create Web Service** → wait 3-5 minutes for build.

Your API URL: `https://inkwell-api.onrender.com`

---

## 🌐 Deploy to Vercel (Frontend)

### Step 1 — Install Vercel CLI

```bash
npm install -g vercel
```

### Step 2 — Update API URL

Open `frontend/assets/js/api.js` line 2:

```js
const API_BASE = window.INKWELL_API || "https://inkwell-api.onrender.com";
```

Replace with your actual Render URL.

### Step 3 — Deploy Frontend

```bash
cd frontend
vercel
```

Follow the prompts:
- Set up project? **Y**
- Which scope? (select your account)
- Link to existing project? **N**
- Project name: `inkwell-blog`
- Directory: `./` (current)
- Override settings? **N**

### Step 4 — Set Production URL

```bash
vercel --prod
```

Your app goes live at: `https://inkwell-blog.vercel.app`

### Step 5 — Update CORS on Render

Go back to Render → Environment → update `CORS_ORIGINS`:
```
https://inkwell-blog.vercel.app
```
Redeploy the Render service.

---

## 🔧 Common Issues & Fixes

### Backend won't start
```bash
# Make sure venv is activated
source venv/bin/activate  # or venv\Scripts\activate on Windows
# Make sure .env exists
cat .env
```

### CORS errors in browser
- Check `CORS_ORIGINS` in `.env` matches your frontend URL exactly
- Restart the backend after changing `.env`

### "relation does not exist" (database error)
- Tables auto-create on startup. Check DB URL is correct.
- Run: `python -c "from app.core.database import engine, Base; from app.models import *; Base.metadata.create_all(engine)"`

### Images not loading
- Unsplash images need internet access
- For uploaded images: check `UPLOAD_DIR=uploads` in `.env`

### Live Server shows wrong port
- Default is `5500`. If it's different, update `CORS_ORIGINS` in `.env`

---

## 📌 API Reference

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/auth/signup` | ❌ | Create account |
| POST | `/auth/login` | ❌ | Get JWT token |
| GET | `/auth/me` | ✅ | Get current user |
| PUT | `/auth/me` | ✅ | Update profile |
| GET | `/blogs` | ❌ | List blogs (search, filter, sort) |
| POST | `/blogs` | ✅ | Create blog |
| GET | `/blogs/{id}` | ❌ | Get single blog |
| PUT | `/blogs/{id}` | ✅ | Update blog |
| DELETE | `/blogs/{id}` | ✅ | Delete blog |
| GET | `/blogs/trending` | ❌ | Top blogs by views |
| GET | `/blogs/recent` | ❌ | Latest blogs |
| POST | `/likes?blog_id=X` | ✅ | Toggle like |
| GET | `/likes` | ✅ | My liked blogs |
| POST | `/bookmarks?blog_id=X` | ✅ | Toggle bookmark |
| GET | `/bookmarks` | ✅ | My bookmarks |
| POST | `/blogs/{id}/comments` | ✅ | Add comment |
| GET | `/blogs/{id}/comments` | ❌ | Get comments |
| GET | `/recently-viewed` | ✅ | Recently viewed |
| GET | `/analytics/me` | ✅ | My blog analytics |

---

## 🏆 Portfolio Talking Points

- **JWT Authentication** — stateless, secure, 7-day tokens
- **Full CRUD** — create, read, update, delete with authorization
- **Real-time search** — debounced frontend + backend full-text search
- **Analytics dashboard** — views, likes, comments, category breakdown
- **Relational database** — PostgreSQL with SQLAlchemy ORM, proper foreign keys
- **REST API** — documented with OpenAPI/Swagger at `/docs`
- **Responsive design** — works on mobile, tablet, desktop
- **Production deployment** — Render (backend) + Vercel (frontend)
