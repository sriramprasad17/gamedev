# REST API Documentation

Base URL (local development): `http://127.0.0.1:5001/api` (also proxied via `/api` on Vite dev server `http://localhost:5173`).

Authentication uses **Bearer JWT Tokens**:

```http
Authorization: Bearer <access_token>
```

---

## Health

| Method | Endpoint | Auth | Description |
| --- | --- | --- | --- |
| `GET` | `/api/health` | Public | Verify backend API status |

---

## Authentication (`/api/auth`)

| Method | Endpoint | Auth | Description |
| --- | --- | --- | --- |
| `POST` | `/api/auth/register` | Public | Register a new `student` account (`full_name`, `email`, `password`, optional `institution`, `experience_level`) |
| `POST` | `/api/auth/login` | Public | Authenticate user and receive JWT `access_token` |
| `POST` | `/api/auth/logout` | JWT | Revoke current JWT JTI token server-side |
| `GET` | `/api/auth/me` | JWT | Fetch authenticated user record with summary counts |

**Status Codes:** `201` Created, `200` OK, `400` Validation Error, `401` Unauthorized, `403` Deactivated, `409` Duplicate Email.

---

## Users & Profile (`/api/users`)

| Method | Endpoint | Auth | Description |
| --- | --- | --- | --- |
| `GET` | `/api/users/profile` | JWT | Get logged-in user profile and activity stats |
| `PUT` / `PATCH` | `/api/users/profile` | JWT | Update `full_name`, `institution`, `experience_level`, `bio` |
| `PUT` | `/api/users/change-password` | JWT | Change password (`current_password`, `new_password`) |

---

## Frameworks (`/api/frameworks`)

| Method | Endpoint | Auth | Description |
| --- | --- | --- | --- |
| `GET` | `/api/frameworks` | Optional JWT | List all active frameworks with module/task/question counts (and user progress if signed in) |
| `GET` | `/api/frameworks/<slug_or_id>` | Optional JWT | Full framework details including all 5 modules, tasks, progress, and assessment summary |

---

## Learning Modules (`/api/modules`)

| Method | Endpoint | Auth | Description |
| --- | --- | --- | --- |
| `GET` | `/api/modules` | Public | List all published learning modules with nested tasks |
| `GET` | `/api/modules/framework/<slug_or_id>` | Optional JWT | List 5 modules for a specific framework |
| `GET` | `/api/modules/<id>` | Optional JWT | Get single learning module details |

---

## Practical Tasks (`/api/tasks`)

| Method | Endpoint | Auth | Description |
| --- | --- | --- | --- |
| `GET` | `/api/tasks/framework/<slug_or_id>` | JWT | List all practical tasks + user progress + active session |
| `GET` | `/api/tasks/<id>` | JWT | View task details (**never** auto-completes or auto-starts) |
| `POST` | `/api/tasks/<id>/start` | JWT | Set status `in_progress` and create/resume an active learning session |
| `POST` | `/api/tasks/<id>/complete` | JWT | Submit task completion with required `difficulty_rating` (1–5), optional `submission_notes` & `final_active_delta_seconds` |

---

## Progress (`/api/progress`)

| Method | Endpoint | Auth | Description |
| --- | --- | --- | --- |
| `GET` | `/api/progress/summary` | JWT | Overall and per-framework completion metrics using `(Completed / Total) × 100` |
| `GET` | `/api/progress/framework/<slug_or_id>` | JWT | Progress records for a single framework |
| `GET` | `/api/progress/history` | JWT | Detailed progress records + recent learning sessions |

---

## Active Learning Sessions (`/api/sessions`)

| Method | Endpoint | Auth | Description |
| --- | --- | --- | --- |
| `GET` | `/api/sessions/active` | JWT | Fetch the user's currently active session (if any) |
| `POST` | `/api/sessions/start` | JWT | Start a new session for `task_id` |
| `POST` | `/api/sessions/<id>/heartbeat` | JWT | Record verified active seconds (`delta_seconds` bounded by wall clock & 60s max cap) |
| `POST` | `/api/sessions/<id>/pause` | JWT | Pause session (also triggered automatically on tab blur) |
| `POST` | `/api/sessions/<id>/resume` | JWT | Resume a paused session |
| `POST` | `/api/sessions/<id>/end` | JWT | End a session and sync total active seconds to `user_progress` |
| `GET` | `/api/sessions/history` | JWT | List past session logs (up to 100 most recent) |

---

## Assessments (`/api/assessments`)

| Method | Endpoint | Auth | Description |
| --- | --- | --- | --- |
| `GET` | `/api/assessments/framework/<slug_or_id>/questions?type=pre\|post` | JWT | Fetch active MCQ questions (**correct_option omitted**) + prior attempts |
| `POST` | `/api/assessments/submit` | JWT | Submit complete answers (`framework_id`/`framework_slug`, `assessment_type`, `answers`, `time_taken_seconds`); creates an immutable timestamped attempt |
| `GET` | `/api/assessments/attempts` | JWT | List user's historical attempts (filterable by `?framework=slug`) |
| `GET` | `/api/assessments/attempts/<id>` | JWT | Fetch detailed graded answers + explanations for an attempt |
| `GET` | `/api/assessments/framework/<slug_or_id>/summary` | JWT | Summary of pre-test, post-test, and score gain |

---

## Analytics & Comparison (`/api/analytics`)

| Method | Endpoint | Auth | Description |
| --- | --- | --- | --- |
| `GET` | `/api/analytics/dashboard` | JWT | Live personal dashboard statistics, continue learning recommendation, recent activity |
| `GET` | `/api/analytics/charts` | JWT | Real data series for all 6 student Chart.js visualizations |
| `GET` | `/api/analytics/comparison` | Public | Objective comparison across frameworks. Supports query params: `data_scope=real\|demo\|all`, `frameworks=unity,godot`, `start_date=YYYY-MM-DD`, `end_date=YYYY-MM-DD` |

---

## Feedback (`/api/feedback`)

| Method | Endpoint | Auth | Description |
| --- | --- | --- | --- |
| `GET` | `/api/feedback/mine` | JWT | List authenticated student's feedback submissions |
| `GET` | `/api/feedback/framework/<slug_or_id>?data_scope=real\|demo\|all` | Public | List feedback entries for a framework |
| `POST` | `/api/feedback` | JWT | Create feedback (`framework_slug`/`framework_id`, `overall_rating` 1–5, `difficulty_rating` 1–5, `learning_experience`, optional `challenges_faced`, `suggestions`) |
| `PUT` | `/api/feedback/<id>` | JWT (Owner/Admin) | Update feedback entry |
| `DELETE` | `/api/feedback/<id>` | JWT (Owner/Admin) | Delete feedback entry |

---

## Administration (`/api/admin`) — Admin Role Only (`403` for Students)

| Resource | Endpoints |
| --- | --- |
| Overview | `GET /api/admin/overview?data_scope=all\|real\|demo` |
| Users | `GET /api/admin/users`, `PATCH /api/admin/users/<id>/status` |
| Progress | `GET /api/admin/progress` |
| Feedback | `GET /api/admin/feedback` |
| Frameworks | `GET /api/admin/frameworks`, `POST /api/admin/frameworks`, `PUT /api/admin/frameworks/<id>`, `DELETE /api/admin/frameworks/<id>` |
| Modules | `GET /api/admin/modules`, `POST /api/admin/modules`, `PUT /api/admin/modules/<id>`, `DELETE /api/admin/modules/<id>` |
| Tasks | `GET /api/admin/tasks`, `POST /api/admin/tasks`, `PUT /api/admin/tasks/<id>`, `DELETE /api/admin/tasks/<id>` |
| Questions | `GET /api/admin/questions`, `POST /api/admin/questions`, `PUT /api/admin/questions/<id>`, `DELETE /api/admin/questions/<id>` |
