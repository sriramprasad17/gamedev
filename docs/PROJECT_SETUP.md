# Project Setup Guide — macOS (Apple Silicon / ARM64)

This guide covers complete step-by-step setup on macOS Apple Silicon (M1 / M2 / M3 / M4).

---

## 1. Prerequisites

Check installed tools in Terminal:

```bash
python3 --version   # Python 3.10+ (tested on Python 3.14 arm64)
node --version      # Node.js 18+ (tested on Node v26)
npm --version       # npm 9+
git --version
/usr/local/mysql/bin/mysql --version   # or `mysql --version` if on PATH
```

If `mysql` is not on your shell `PATH`, add it to `~/.zshrc`:

```bash
echo 'export PATH="/usr/local/mysql/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc
```

If you need to install MySQL via Homebrew instead of the official macOS installer:

```bash
brew install mysql
brew services start mysql
mysql_secure_installation
```

---

## 2. Create the MySQL Database

Log into MySQL as `root` (or your dedicated DB user) and create `game_learning_analysis`:

```bash
/usr/local/mysql/bin/mysql -u root -p
```

Inside the MySQL prompt:

```sql
CREATE DATABASE IF NOT EXISTS game_learning_analysis
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

SHOW DATABASES;
EXIT;
```

*(Optional best practice)* Create a dedicated local MySQL user instead of using `root`:

```sql
CREATE USER 'gla_user'@'127.0.0.1' IDENTIFIED BY 'YourStrongLocalPassword!';
GRANT ALL PRIVILEGES ON game_learning_analysis.* TO 'gla_user'@'127.0.0.1';
FLUSH PRIVILEGES;
```

---

## 3. Configure Environment Variables

Never commit `.env` files to Git. Copy the provided templates:

```bash
cd game-learning-analysis
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
```

Generate strong random keys for Flask and JWT:

```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
python3 -c "import secrets; print(secrets.token_hex(32))"
```

Update `backend/.env`:

```env
FLASK_ENV=development
FLASK_DEBUG=1
SECRET_KEY=<paste-first-generated-key>
JWT_SECRET_KEY=<paste-second-generated-key>
JWT_ACCESS_TOKEN_EXPIRES_HOURS=12

DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=<your-mysql-password>
DB_NAME=game_learning_analysis

CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

---

## 4. Backend Setup (Python Virtual Environment)

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

---

## 5. Run Flask-Migrate Migrations

With `backend/venv` activated and MySQL running:

```bash
cd backend
source venv/bin/activate
export FLASK_APP=run.py

flask db init
flask db migrate -m "Initial schema for game_learning_analysis"
flask db upgrade
```

---

## 6. Seed the Database

The seeding script is **idempotent** (safe to run multiple times without creating duplicates):

```bash
cd backend
source venv/bin/activate
python ../database/seed.py
```

This seeds:
- **4 Frameworks:** Unity, Unreal Engine, Godot, Cocos2d
- **20 Learning Modules:** 5 beginner modules per framework
- **20 Practical Tasks:** 5 hands-on tasks per framework
- **40 Assessment Questions:** 5 Pre-Test + 5 Post-Test topic-aligned MCQs per framework
- **1 Admin Account:** credentials controlled by `SEED_ADMIN_EMAIL` / `SEED_ADMIN_PASSWORD`
- **5 Clearly Labelled Demo Students (`is_demo = True`):** kept strictly separate from real student data

---

## 7. Frontend Setup (Node.js / Vite)

```bash
cd frontend
npm install
```

---

## 8. Running the Full Application (Two Terminals)

> **Why port 5001?** On macOS, **AirPlay Receiver** binds to port `5000` by default. This project configures Flask on `5001` and proxies `/api` cleanly from Vite (`5173`) to `http://127.0.0.1:5001`.

**Terminal 1 — Flask Backend:**

```bash
cd game-learning-analysis/backend
source venv/bin/activate
python run.py
```

Verify health endpoint: http://127.0.0.1:5001/api/health

**Terminal 2 — React Frontend:**

```bash
cd game-learning-analysis/frontend
npm run dev
```

Open: **http://localhost:5173**

---

## 9. Testing

### Backend Automated Tests (Pytest)
Uses isolated in-memory SQLite (`TestingConfig`) so your MySQL data is never modified during test runs:

```bash
cd game-learning-analysis/backend
source venv/bin/activate
pytest -v
```

### Frontend Production Build Check

```bash
cd game-learning-analysis/frontend
npm run build
```

### Common Troubleshooting

- **`Can't connect to MySQL server`**: Confirm MySQL is running (`brew services start mysql` or System Settings -> MySQL -> Start MySQL Server). Verify `DB_HOST=127.0.0.1` (TCP) and `DB_PORT=3306`.
- **`Access denied for user 'root'@'localhost'`**: Double-check `DB_PASSWORD` inside `backend/.env`. Special characters are safely URL-encoded automatically by `config.py`.
- **CORS errors**: Confirm `CORS_ORIGINS` in `backend/.env` matches the exact browser origin (`http://localhost:5173`).
