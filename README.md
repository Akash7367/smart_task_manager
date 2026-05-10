# 🚀 Smart Task Management System

> **Python Development Internship Assignment — Sankar Group**

A full-featured Task Management Web Application built with **Flask**, **PostgreSQL/SQLite**, **WebSockets (Socket.IO)**, **Pandas & NumPy** analytics, and a premium dark-themed responsive UI.

---

## 📸 Screenshots

> Register → Login → Dashboard with live analytics, task table, donut chart, and real-time WebSocket notifications.

---

## ✨ Features

| Feature | Details |
|---|---|
| 🔐 **Authentication** | Register, Login, Logout with bcrypt-hashed passwords |
| 📋 **Task Management** | Full CRUD — Add, Edit, Delete, Quick-Complete tasks |
| 🔌 **REST API** | GET, POST, PUT, DELETE, PATCH with JSON responses |
| 🗄️ **Database** | SQLite (default, zero-setup) or PostgreSQL |
| 📊 **Analytics** | Pandas DataFrames + NumPy stats — totals, trends, averages |
| ⚡ **WebSockets** | Real-time task updates & live notifications via Socket.IO |
| 🎨 **Frontend** | Responsive dark UI, donut chart, trend bars, priority badges |

---

## 🛠 Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.10+, Flask 3.x, Flask-Login, Flask-SocketIO |
| Database | PostgreSQL (prod) / SQLite (dev) via SQLAlchemy ORM |
| Analytics | **Pandas 2.x**, **NumPy 1.26** |
| Frontend | HTML5, Vanilla CSS, Vanilla JavaScript, Socket.IO client |
| Real-time | Flask-SocketIO with threading mode |

---

## 📁 Project Structure

```
smart_task_management/
├── app.py                  # Application entry point + SocketIO init
├── config.py               # Config — SQLite default, PostgreSQL via env
├── extensions.py           # Shared Flask extensions (db, login_manager)
├── models.py               # SQLAlchemy models: User, Task
├── socket_events.py        # WebSocket event handlers
├── schema.sql              # PostgreSQL schema (tables, indexes, triggers)
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables (not committed)
├── .env.example            # Template for environment variables
├── README.md
├── routes/
│   ├── auth.py             # POST /auth/register, /login | GET /logout
│   ├── tasks.py            # REST API: /api/tasks/ (CRUD)
│   ├── analytics.py        # GET /api/analytics/summary (Pandas + NumPy)
│   └── main.py             # Dashboard route
├── templates/
│   ├── base.html           # Layout: navbar, toasts, WebSocket init
│   ├── dashboard.html      # Main dashboard with analytics + task table
│   └── auth/
│       ├── login.html
│       ├── register.html
│       └── profile.html
└── static/
    ├── css/style.css       # Full design system (dark theme)
    └── js/
        ├── app.js          # WebSocket client + global utilities
        └── dashboard.js    # Task CRUD + analytics rendering
```

---

## ⚡ Quick Setup (SQLite — Recommended for Demo)

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/smart-task-management.git
cd smart-task-management
```

### 2. Create and activate virtual environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the application
```bash
python app.py
```

### 5. Open in browser
```
http://127.0.0.1:5000
```

> ✅ **That's it!** SQLite database is created automatically. No additional setup needed.

---

## 🐘 PostgreSQL Setup (Optional)

### 1. Create database
```sql
psql -U postgres
CREATE DATABASE smart_task_db;
\q
psql -U postgres -d smart_task_db -f schema.sql
```

### 2. Update `.env`
```env
DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/smart_task_db
```

### 3. Run as normal
```bash
python app.py
```

---

## 🔌 REST API Reference

### Authentication

| Method | Endpoint | Body | Description |
|--------|----------|------|-------------|
| `POST` | `/auth/register` | `{username, email, password, confirm_password}` | Register new user |
| `POST` | `/auth/login` | `{username_or_email, password, remember}` | Login |
| `GET`  | `/auth/logout` | — | Logout |

### Tasks

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/tasks/` | Get all tasks (supports `?status=` & `?priority=` filters) |
| `GET` | `/api/tasks/<id>` | Get single task |
| `POST` | `/api/tasks/` | Create new task |
| `PUT` | `/api/tasks/<id>` | Update task (all fields) |
| `DELETE` | `/api/tasks/<id>` | Delete task |
| `PATCH` | `/api/tasks/<id>/status` | Quick status update |

### Task Payload
```json
{
  "title": "Build the Flask API",
  "description": "Implement all REST endpoints",
  "priority": "high",
  "status": "in_progress",
  "due_date": "2026-05-11T23:59:00"
}
```
**Valid priorities:** `low` · `medium` · `high` · `critical`  
**Valid statuses:** `pending` · `in_progress` · `completed` · `cancelled`

### Analytics

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/analytics/summary` | Full Pandas/NumPy analytics |
| `GET` | `/api/analytics/export` | Export all tasks as JSON |

#### Analytics Response Sample
```json
{
  "analytics": {
    "total_tasks": 10,
    "completed_tasks": 6,
    "pending_tasks": 2,
    "in_progress_tasks": 2,
    "completion_percentage": 60.0,
    "avg_completion_time_hours": 4.5,
    "overdue_tasks": 1,
    "tasks_this_week": 5,
    "priority_breakdown": {"high": 3, "medium": 5, "low": 2},
    "weekly_trend": [{"date": "2026-05-10", "count": 3}]
  }
}
```

---

## ⚡ WebSocket Events

| Event | Direction | Description |
|-------|-----------|-------------|
| `connect` | Client→Server | Auto-joins user room |
| `task_update` | Server→Client | Real-time task created/updated/deleted |
| `ping_server` | Client→Server | Heartbeat |
| `pong_server` | Server→Client | Heartbeat response |

---

## 📊 Analytics Module (Pandas & NumPy)

The `/api/analytics/summary` endpoint uses:

- **`pd.DataFrame`** — converts SQLAlchemy Task objects to tabular data
- **`value_counts()`** — status and priority breakdowns
- **`numpy.mean()`** — average task completion time
- **`numpy.round()`** — completion percentage
- **`numpy.std()`** — priority score standard deviation
- **Date arithmetic** — weekly trend over last 7 days

---

## 🌍 Environment Variables

| Variable | Default | Description |
|---|---|---|
| `SECRET_KEY` | (set in .env) | Flask session signing key |
| `DATABASE_URL` | SQLite | PostgreSQL URI if using Postgres |
| `JWT_SECRET` | (set in .env) | API token secret |
| `FLASK_ENV` | `development` | Environment mode |

---

## 📋 Requirements

```
Flask==3.0.3
Flask-SQLAlchemy==3.1.1
Flask-Login==0.6.3
Flask-SocketIO==5.3.6
psycopg2-binary==2.9.9
python-dotenv==1.0.1
pandas==2.2.2
numpy==1.26.4
Werkzeug==3.0.3
eventlet==0.36.1
```

---

## 👨‍💻 Author

**Akash**  
Python Development Internship — Sankar Group  
Submission: May 2026

---

## 📄 License

MIT License — Free to use and modify.
