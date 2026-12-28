# Database Design — `game_learning_analysis` (MySQL)

The relational database uses InnoDB with `utf8mb4_unicode_ci` encoding, foreign keys with cascading deletes where appropriate, unique constraints to prevent duplicate rows, check constraints on ratings and durations, indexes on hot lookup columns, and an `is_demo` boolean flag across research tables to strictly separate demonstration records from real student submissions.

---

## Entity-Relationship Overview

```text
users (1) ───────< (N) user_progress       (N) >─────── (1) learning_tasks
users (1) ───────< (N) learning_sessions   (N) >─────── (1) learning_tasks
users (1) ───────< (N) assessment_attempts (1) ───────< (N) assessment_answers
users (1) ───────< (N) feedback            (N) >─────── (1) frameworks

frameworks (1) ──< (N) learning_modules    (1) ───────< (N) learning_tasks
frameworks (1) ──< (N) assessment_questions (1) ──────< (N) assessment_answers
```

---

## Tables (10 Required Tables)

1. **`users`**
   - PK: `id`
   - Unique/Indexed: `email`
   - Columns: `full_name`, `password_hash` (bcrypt), `role` (`student`|`admin`), `institution`, `experience_level`, `bio`, `is_demo`, `is_active`, `created_at`, `updated_at`

2. **`frameworks`**
   - PK: `id`
   - Unique/Indexed: `name`, `slug`
   - Columns: `tagline`, `description`, `primary_language`, `difficulty_label`, `paradigm`, `best_for`, `learning_curve_note`, `official_url`, `accent_color`, `icon_key`, `estimated_total_hours`, `display_order`, `is_active`, `created_at`, `updated_at`

3. **`learning_modules`**
   - PK: `id`, FK: `framework_id -> frameworks.id`
   - Unique: `(framework_id, module_number)`
   - Columns: `title`, `description`, `objectives` (JSON), `learning_materials` (JSON), `expected_outcome`, `estimated_minutes`, `difficulty_level`, `is_published`, `created_at`, `updated_at`

4. **`learning_tasks`**
   - PK: `id`, FKs: `module_id -> learning_modules.id`, `framework_id -> frameworks.id`
   - Unique: `(framework_id, task_number)`
   - Columns: `title`, `instructions`, `steps` (JSON), `expected_outcome`, `estimated_minutes`, `submission_prompt`, `created_at`, `updated_at`

5. **`user_progress`**
   - PK: `id`, FKs: `user_id`, `framework_id`, `module_id`, `task_id`
   - Unique: `(user_id, task_id)`
   - Checks: `difficulty_rating BETWEEN 1 AND 5`, `time_spent_seconds >= 0`
   - Columns: `status` (`not_started`|`in_progress`|`completed`), `started_at`, `completed_at`, `time_spent_seconds`, `difficulty_rating`, `submission_notes`, `is_demo`, `created_at`, `updated_at`

6. **`learning_sessions`**
   - PK: `id`, FKs: `user_id`, `framework_id`, `module_id` (nullable SET NULL), `task_id`
   - Check: `active_seconds >= 0`
   - Columns: `started_at`, `last_heartbeat_at`, `ended_at`, `active_seconds`, `is_active`, `status` (`active`|`paused`|`completed`|`abandoned`), `is_demo`, `created_at`, `updated_at`

7. **`assessment_questions`**
   - PK: `id`, FK: `framework_id`
   - Columns: `assessment_type` (`pre`|`post`), `question_text`, `option_a..d`, `correct_option` (`A`..`D`), `explanation`, `topic_tag`, `difficulty` (`easy`|`medium`), `question_order`, `is_active`, `created_at`, `updated_at`

8. **`assessment_attempts`**
   - PK: `id`, FKs: `user_id`, `framework_id`
   - Append-only historical log (never overwrites prior attempts)
   - Columns: `assessment_type` (`pre`|`post`), `attempt_number`, `score`, `total_questions`, `percentage`, `time_taken_seconds`, `submitted_at`, `is_demo`, `created_at`, `updated_at`

9. **`assessment_answers`**
   - PK: `id`, FKs: `attempt_id -> assessment_attempts.id`, `question_id -> assessment_questions.id`
   - Unique: `(attempt_id, question_id)`
   - Columns: `selected_option`, `is_correct`, `created_at`

10. **`feedback`**
    - PK: `id`, FKs: `user_id`, `framework_id`
    - Checks: `overall_rating BETWEEN 1 AND 5`, `difficulty_rating BETWEEN 1 AND 5`
    - Columns: `learning_experience`, `challenges_faced`, `suggestions`, `is_demo`, `created_at`, `updated_at`

---

## Key Calculations

- **Progress Percentage:** `(COUNT(completed tasks) / COUNT(total tasks)) × 100`
- **Pre/Post Improvement:** Paired average of `(latest post % − first pre %)` across learners who took both tests (falls back to cohort mean difference when unpaired).
- **Verified Active Learning Time:** Sum of `learning_sessions.active_seconds` accumulated via bounded heartbeats (`<= 60s` per pulse, bounded by server wall-clock delta, auto-paused on tab blur).
