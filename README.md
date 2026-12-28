# Beginner Game Development Framework Learning Progression Analysis

A full-stack academic capstone research web application designed to help beginners learn four major game development frameworks (**Unity**, **Unreal Engine**, **Godot**, and **Cocos2d**), track verified active learning progression, evaluate conceptual gains via matched pre-test/post-test assessments, and compare frameworks objectively using real database-backed visualizations.

---

## Technology Stack

| Layer | Technologies |
| --- | --- |
| **Frontend** | React 18 (Vite), JavaScript, HTML5, CSS3, React Router v7, Axios, Chart.js (`react-chartjs-2`), Lucide React |
| **Backend** | Python 3, Flask 3, Flask-CORS, Flask-SQLAlchemy, Flask-Migrate, Flask-JWT-Extended, Flask-Bcrypt |
| **Database** | MySQL (`game_learning_analysis`), SQLAlchemy ORM, PyMySQL |
| **Testing** | Pytest (backend API & RBAC test suite), Vite production build verification |

---

## Application Modules (All 12 Implemented)

1. **Home Page** — Research overview, project objectives, framework previews, Login/Register/Start Learning CTAs, and footer.
2. **Authentication & Profile** — Secure registration, bcrypt password hashing, JWT auth, server-side logout revocation, protected routes, profile editing, password change.
3. **Student Dashboard** — Real database statistics (learning hours, frameworks explored, completed tasks, overall %, avg assessment score), Continue Learning card, framework progress bars, recent activity feed.
4. **Framework Selection** — Four dedicated framework cards (Unity, Unreal Engine, Godot, Cocos2d) with custom vector logos, languages, paradigms, beginner setup notes, and progress status.
5. **Learning Modules** — 20 beginner modules (5 per framework) with learning objectives, descriptions, resource links, expected outcomes, estimated durations, and completion status.
6. **Practical Tasks** — 20 hands-on tasks (5 per framework) with step checklists, **verified active session timer** (heartbeat capped at 60s, auto-pauses on tab blur via `visibilitychange`), difficulty ratings (1–5), and completion notes. Tasks are **never** auto-completed when simply opened.
7. **Learning Progress Tracking** — Progress formula `Progress % = (Completed Tasks / Total Tasks) × 100`, framework breakdown table, and full session history.
8. **Pre-Test & Post-Test Assessments** — 40 matched MCQs (5 pre + 5 post per framework aligned by `topic_tag`), hidden answer keys during attempts, automatic grading, and **immutable timestamped attempts** (history is never overwritten).
9. **Learning Progress Analytics** — 6 live Chart.js charts (task completion, learning hours, assessment score average, cumulative progression timeline, pre vs post score comparison, difficulty ratings) with clean empty states.
10. **Framework Comparison Dashboard** — Objective cross-framework metrics with framework checkboxes, date range filters, qualitative feedback excerpts, and explicit toggle between **Actual Student Data**, **Demo Dataset**, and **Combined**.
11. **User Feedback** — Submit, review, and delete framework experience ratings, difficulty ratings, challenges faced, and suggestions.
12. **Admin Dashboard** — Role-protected (`admin` only) management of users, frameworks, modules, practical tasks, assessment questions, student progress, analytics, and feedback.

---

## Project Structure

```text
game-learning-analysis/
├── frontend/
│   ├── src/
│   │   ├── components/      # FrameworkLogo, ProtectedRoute, UIStates
│   │   ├── context/         # AuthContext (JWT & session state)
│   │   ├── layouts/         # PublicLayout, DashboardLayout (responsive sidebar)
│   │   ├── pages/           # All 13 application pages
│   │   ├── services/        # Axios API client & error handler
│   │   ├── styles/          # Design tokens (tokens.css) & global styles
│   │   ├── utils/           # Chart.js setup & format helpers
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── package.json
│   ├── vite.config.js
│   └── .env.example
├── backend/
│   ├── app/
│   │   ├── models/          # All 10 SQLAlchemy ORM models
│   │   ├── routes/          # 11 Flask API blueprints
│   │   ├── services/        # Analytics & comparison aggregation service
│   │   ├── utils/           # Auth decorators, validators, helpers
│   │   └── __init__.py      # Application factory
│   ├── tests/
│   │   └── test_api.py      # Automated pytest suite
│   ├── config.py
│   ├── run.py               # Runs Flask on port 5001 (avoids macOS AirPlay on 5000)
│   ├── requirements.txt
│   └── .env.example
├── database/
│   └── seed.py              # Idempotent seed: 4 frameworks, 20 modules, 20 tasks, 40 Qs, demo cohort
├── docs/
│   ├── API_DOCUMENTATION.md
│   ├── DATABASE_DESIGN.md
│   └── PROJECT_SETUP.md
└── README.md
```

---

## Quick Start (macOS Apple Silicon)

Detailed instructions are available in [docs/PROJECT_SETUP.md](docs/PROJECT_SETUP.md).

### 1. Create MySQL Database

```bash
/usr/local/mysql/bin/mysql -u root -p -e "CREATE DATABASE IF NOT EXISTS game_learning_analysis CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
```

### 2. Configure Environment Variables

```bash
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
# Edit backend/.env with your MySQL password, SECRET_KEY, and JWT_SECRET_KEY
```

### 3. Initialize Migrations & Seed Database

```bash
cd backend
source venv/bin/activate
export FLASK_APP=run.py
flask db init
flask db migrate -m "Initial schema for game_learning_analysis"
flask db upgrade
python ../database/seed.py
```

### 4. Run Both Servers (Two Terminals)

**Terminal 1 — Flask Backend (Port 5001):**
```bash
cd backend
source venv/bin/activate
python run.py
```

**Terminal 2 — React Frontend (Port 5173):**
```bash
cd frontend
npm run dev
```

Open **http://localhost:5173** in your browser.

> **Seeded Admin Login (change via `backend/.env`):**
> Email: `admin@gamelearn.edu` (configurable via `SEED_ADMIN_EMAIL`)
> Password: set via `SEED_ADMIN_PASSWORD` in `backend/.env` (default in seed script: `ChangeMeAdmin!2026`).
>
> **Demo Dataset Separation:**
> The 5 seeded synthetic students (`demo.*@gamelearn.edu`) are flagged with `is_demo = TRUE` and are strictly excluded from **Actual Student Data** views unless the user explicitly chooses **Demo Dataset** or **Combined** on the Comparison page.

---

## Running Automated Tests

```bash
cd backend
source venv/bin/activate
pytest -v
```

Frontend production build check:

```bash
cd frontend
npm run build
```

---

## Documentation

- [Project Setup Guide (macOS Apple Silicon)](docs/PROJECT_SETUP.md)
- [REST API Documentation](docs/API_DOCUMENTATION.md)
- [Database Schema Design (`game_learning_analysis`)](docs/DATABASE_DESIGN.md)
