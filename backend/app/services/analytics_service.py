from collections import defaultdict
from sqlalchemy import func
from app.extensions import db
from app.models import (
    Framework,
    LearningTask,
    UserProgress,
    LearningSession,
    AssessmentAttempt,
    Feedback,
    User,
)
from app.utils.helpers import apply_data_scope, parse_iso_date


def _round_or_none(val, digits=1):
    if val is None:
        return None
    return round(float(val), digits)


def build_student_dashboard(user_id: int) -> dict:
    frameworks = (
        Framework.query.filter_by(is_active=True)
        .order_by(Framework.display_order, Framework.id)
        .all()
    )
    total_tasks_all = LearningTask.query.count()
    progress_rows = UserProgress.query.filter_by(user_id=user_id).all()
    progress_by_task = {p.task_id: p for p in progress_rows}

    total_seconds = sum((p.time_spent_seconds or 0) for p in progress_rows)
    completed_tasks = sum(1 for p in progress_rows if p.status == "completed")
    in_progress_tasks = sum(1 for p in progress_rows if p.status == "in_progress")

    explored_fw_ids = {
        p.framework_id
        for p in progress_rows
        if p.status in ("in_progress", "completed") or (p.time_spent_seconds or 0) > 0
    }
    attempts = (
        AssessmentAttempt.query.filter_by(user_id=user_id)
        .order_by(AssessmentAttempt.submitted_at.desc())
        .all()
    )
    for a in attempts:
        explored_fw_ids.add(a.framework_id)

    avg_assessment_score = (
        round(sum(a.percentage for a in attempts) / len(attempts), 1)
        if attempts
        else None
    )

    overall_progress_pct = (
        round((completed_tasks / total_tasks_all) * 100.0, 1)
        if total_tasks_all > 0
        else 0.0
    )

    framework_progress = []
    continue_learning = None

    for fw in frameworks:
        fw_tasks = sorted(fw.tasks, key=lambda t: t.task_number)
        fw_total = len(fw_tasks)
        fw_completed = sum(
            1
            for t in fw_tasks
            if t.id in progress_by_task and progress_by_task[t.id].status == "completed"
        )
        fw_in_progress = sum(
            1
            for t in fw_tasks
            if t.id in progress_by_task
            and progress_by_task[t.id].status == "in_progress"
        )
        fw_seconds = sum(
            (progress_by_task[t.id].time_spent_seconds or 0)
            for t in fw_tasks
            if t.id in progress_by_task
        )
        fw_pct = round((fw_completed / fw_total) * 100.0, 1) if fw_total > 0 else 0.0

        fw_attempts = [a for a in attempts if a.framework_id == fw.id]
        pre_attempts = [a for a in fw_attempts if a.assessment_type == "pre"]
        post_attempts = [a for a in fw_attempts if a.assessment_type == "post"]
        latest_pre = pre_attempts[0].percentage if pre_attempts else None
        latest_post = post_attempts[0].percentage if post_attempts else None

        next_task = None
        for t in fw_tasks:
            prog = progress_by_task.get(t.id)
            if not prog or prog.status != "completed":
                next_task = t
                break

        entry = {
            "framework_id": fw.id,
            "name": fw.name,
            "slug": fw.slug,
            "primary_language": fw.primary_language,
            "accent_color": fw.accent_color,
            "icon_key": fw.icon_key,
            "total_tasks": fw_total,
            "completed_tasks": fw_completed,
            "in_progress_tasks": fw_in_progress,
            "pending_tasks": max(fw_total - fw_completed, 0),
            "progress_percentage": fw_pct,
            "learning_seconds": fw_seconds,
            "learning_hours": round(fw_seconds / 3600.0, 2),
            "pre_test_score": _round_or_none(latest_pre),
            "post_test_score": _round_or_none(latest_post),
            "next_task": (
                {
                    "id": next_task.id,
                    "title": next_task.title,
                    "task_number": next_task.task_number,
                    "module_id": next_task.module_id,
                    "status": (
                        progress_by_task[next_task.id].status
                        if next_task.id in progress_by_task
                        else "not_started"
                    ),
                }
                if next_task
                else None
            ),
        }
        framework_progress.append(entry)

        if continue_learning is None and next_task is not None and fw_in_progress > 0:
            continue_learning = {
                "framework_name": fw.name,
                "framework_slug": fw.slug,
                "accent_color": fw.accent_color,
                "task_id": next_task.id,
                "task_title": next_task.title,
                "module_id": next_task.module_id,
                "task_number": next_task.task_number,
                "progress_percentage": fw_pct,
                "reason": "in_progress",
            }

    if continue_learning is None:
        for entry in framework_progress:
            if entry["next_task"] is not None:
                continue_learning = {
                    "framework_name": entry["name"],
                    "framework_slug": entry["slug"],
                    "accent_color": entry["accent_color"],
                    "task_id": entry["next_task"]["id"],
                    "task_title": entry["next_task"]["title"],
                    "module_id": entry["next_task"]["module_id"],
                    "task_number": entry["next_task"]["task_number"],
                    "progress_percentage": entry["progress_percentage"],
                    "reason": "next_available",
                }
                break

    # Recent learning activities (tasks + assessments + sessions)
    recent_activities = []
    for p in sorted(
        progress_rows,
        key=lambda x: x.completed_at or x.updated_at or x.created_at,
        reverse=True,
    )[:8]:
        ts = p.completed_at or p.updated_at or p.created_at
        recent_activities.append(
            {
                "type": "task_completed" if p.status == "completed" else "task_started",
                "title": p.task.title if p.task else f"Task #{p.task_id}",
                "framework_name": p.framework.name if p.framework else "",
                "framework_slug": p.framework.slug if p.framework else "",
                "detail": (
                    f"Completed in {round((p.time_spent_seconds or 0)/60.0, 1)} min"
                    if p.status == "completed"
                    else f"In progress ({round((p.time_spent_seconds or 0)/60.0, 1)} min logged)"
                ),
                "timestamp": ts.isoformat() if ts else None,
            }
        )

    for a in attempts[:6]:
        recent_activities.append(
            {
                "type": f"{a.assessment_type}_test",
                "title": f"{a.framework.name if a.framework else ''} {a.assessment_type.title()}-Test (Attempt #{a.attempt_number})",
                "framework_name": a.framework.name if a.framework else "",
                "framework_slug": a.framework.slug if a.framework else "",
                "detail": f"Scored {a.score}/{a.total_questions} ({round(a.percentage, 1)}%)",
                "timestamp": a.submitted_at.isoformat() if a.submitted_at else None,
            }
        )

    recent_activities.sort(key=lambda x: x["timestamp"] or "", reverse=True)
    recent_activities = recent_activities[:10]

    feedback_count = Feedback.query.filter_by(user_id=user_id).count()

    return {
        "summary": {
            "total_learning_hours": round(total_seconds / 3600.0, 2),
            "total_learning_seconds": total_seconds,
            "frameworks_explored": len(explored_fw_ids),
            "total_frameworks": len(frameworks),
            "completed_tasks": completed_tasks,
            "in_progress_tasks": in_progress_tasks,
            "pending_tasks": max(total_tasks_all - completed_tasks, 0),
            "total_tasks": total_tasks_all,
            "overall_progress_percentage": overall_progress_pct,
            "average_assessment_score": avg_assessment_score,
            "total_assessments_taken": len(attempts),
            "feedback_submitted": feedback_count,
        },
        "framework_progress": framework_progress,
        "continue_learning": continue_learning,
        "recent_activities": recent_activities,
    }


def build_student_charts(user_id: int) -> dict:
    """Return real database-backed series for the student analytics page."""
    frameworks = (
        Framework.query.filter_by(is_active=True)
        .order_by(Framework.display_order, Framework.id)
        .all()
    )
    progress_rows = UserProgress.query.filter_by(user_id=user_id).all()
    attempts = (
        AssessmentAttempt.query.filter_by(user_id=user_id)
        .order_by(AssessmentAttempt.submitted_at.asc())
        .all()
    )
    sessions = (
        LearningSession.query.filter_by(user_id=user_id)
        .order_by(LearningSession.started_at.asc())
        .all()
    )
    feedback_rows = Feedback.query.filter_by(user_id=user_id).all()

    task_completion = []
    learning_hours = []
    assessment_comparison = []
    difficulty_ratings = []

    for fw in frameworks:
        fw_total_tasks = len(fw.tasks)
        fw_prog = [p for p in progress_rows if p.framework_id == fw.id]
        completed = sum(1 for p in fw_prog if p.status == "completed")
        pending = max(fw_total_tasks - completed, 0)
        pct = (
            round((completed / fw_total_tasks) * 100.0, 1) if fw_total_tasks > 0 else 0.0
        )
        total_sec = sum((p.time_spent_seconds or 0) for p in fw_prog)

        fw_attempts = [a for a in attempts if a.framework_id == fw.id]
        pre_scores = [a.percentage for a in fw_attempts if a.assessment_type == "pre"]
        post_scores = [a.percentage for a in fw_attempts if a.assessment_type == "post"]
        all_scores = [a.percentage for a in fw_attempts]

        task_diffs = [
            p.difficulty_rating for p in fw_prog if p.difficulty_rating is not None
        ]
        fb_diffs = [
            f.difficulty_rating for f in feedback_rows if f.framework_id == fw.id
        ]
        combined_diffs = task_diffs + fb_diffs

        task_completion.append(
            {
                "framework_id": fw.id,
                "name": fw.name,
                "slug": fw.slug,
                "accent_color": fw.accent_color,
                "completed": completed,
                "pending": pending,
                "total": fw_total_tasks,
                "completion_percentage": pct,
            }
        )
        learning_hours.append(
            {
                "name": fw.name,
                "slug": fw.slug,
                "accent_color": fw.accent_color,
                "hours": round(total_sec / 3600.0, 2),
                "minutes": round(total_sec / 60.0, 1),
            }
        )
        assessment_comparison.append(
            {
                "name": fw.name,
                "slug": fw.slug,
                "accent_color": fw.accent_color,
                "average_score": (
                    round(sum(all_scores) / len(all_scores), 1) if all_scores else None
                ),
                "pre_test_score": (
                    round(sum(pre_scores) / len(pre_scores), 1) if pre_scores else None
                ),
                "post_test_score": (
                    round(sum(post_scores) / len(post_scores), 1)
                    if post_scores
                    else None
                ),
                "first_pre_score": round(pre_scores[0], 1) if pre_scores else None,
                "latest_post_score": round(post_scores[-1], 1) if post_scores else None,
            }
        )
        difficulty_ratings.append(
            {
                "name": fw.name,
                "slug": fw.slug,
                "accent_color": fw.accent_color,
                "avg_difficulty": (
                    round(sum(combined_diffs) / len(combined_diffs), 2)
                    if combined_diffs
                    else None
                ),
                "responses": len(combined_diffs),
            }
        )

    # Progression timeline grouped by date
    daily_completed = defaultdict(int)
    daily_minutes = defaultdict(float)
    for p in progress_rows:
        if p.status == "completed" and p.completed_at:
            day = p.completed_at.strftime("%Y-%m-%d")
            daily_completed[day] += 1
    for s in sessions:
        if s.started_at and (s.active_seconds or 0) > 0:
            day = s.started_at.strftime("%Y-%m-%d")
            daily_minutes[day] += (s.active_seconds or 0) / 60.0

    all_days = sorted(set(daily_completed.keys()) | set(daily_minutes.keys()))
    cumulative_tasks = 0
    progression_timeline = []
    for d in all_days:
        cumulative_tasks += daily_completed[d]
        progression_timeline.append(
            {
                "date": d,
                "completed_on_day": daily_completed[d],
                "cumulative_completed": cumulative_tasks,
                "minutes_learned": round(daily_minutes[d], 1),
            }
        )

    has_data = bool(progress_rows or attempts or sessions or feedback_rows)
    return {
        "has_data": has_data,
        "task_completion": task_completion,
        "learning_hours": learning_hours,
        "assessment_comparison": assessment_comparison,
        "difficulty_ratings": difficulty_ratings,
        "progression_timeline": progression_timeline,
    }


def build_framework_comparison(
    data_scope: str = "real",
    framework_slugs=None,
    start_date: str = None,
    end_date: str = None,
) -> dict:
    """
    Objective cross-framework comparison aggregating only from database records.
    Strictly distinguishes real student data vs demo dataset vs combined.
    """
    scope = (data_scope or "real").lower()
    if scope not in ("real", "demo", "all"):
        scope = "real"

    start_dt = parse_iso_date(start_date, end_of_day=False)
    end_dt = parse_iso_date(end_date, end_of_day=True)

    fw_query = Framework.query.filter_by(is_active=True).order_by(
        Framework.display_order, Framework.id
    )
    if framework_slugs:
        slug_list = [s.strip().lower() for s in framework_slugs if s.strip()]
        if slug_list:
            fw_query = fw_query.filter(Framework.slug.in_(slug_list))
    frameworks = fw_query.all()

    real_student_count = User.query.filter_by(role="student", is_demo=False).count()
    demo_student_count = User.query.filter_by(role="student", is_demo=True).count()

    items = []
    for fw in frameworks:
        fw_total_tasks = len(fw.tasks)

        prog_q = apply_data_scope(
            UserProgress.query.filter_by(framework_id=fw.id), UserProgress, scope
        )
        if start_dt:
            prog_q = prog_q.filter(
                func.coalesce(UserProgress.completed_at, UserProgress.updated_at)
                >= start_dt
            )
        if end_dt:
            prog_q = prog_q.filter(
                func.coalesce(UserProgress.completed_at, UserProgress.updated_at)
                <= end_dt
            )
        prog_rows = prog_q.all()

        # Group progress per student for fair average completion % and hours
        by_user = defaultdict(list)
        for p in prog_rows:
            by_user[p.user_id].append(p)

        student_ids_with_progress = set(by_user.keys())
        completion_pcts = []
        hours_per_student = []
        for uid, rows in by_user.items():
            completed = sum(1 for r in rows if r.status == "completed")
            if fw_total_tasks > 0:
                completion_pcts.append((completed / fw_total_tasks) * 100.0)
            sec = sum((r.time_spent_seconds or 0) for r in rows)
            hours_per_student.append(sec / 3600.0)

        avg_completion = (
            round(sum(completion_pcts) / len(completion_pcts), 1)
            if completion_pcts
            else None
        )
        avg_hours = (
            round(sum(hours_per_student) / len(hours_per_student), 2)
            if hours_per_student
            else None
        )

        # Assessments
        att_q = apply_data_scope(
            AssessmentAttempt.query.filter_by(framework_id=fw.id),
            AssessmentAttempt,
            scope,
        )
        if start_dt:
            att_q = att_q.filter(AssessmentAttempt.submitted_at >= start_dt)
        if end_dt:
            att_q = att_q.filter(AssessmentAttempt.submitted_at <= end_dt)
        attempts = att_q.all()

        pre_scores = [a.percentage for a in attempts if a.assessment_type == "pre"]
        post_scores = [a.percentage for a in attempts if a.assessment_type == "post"]
        all_scores = [a.percentage for a in attempts]

        avg_pre = round(sum(pre_scores) / len(pre_scores), 1) if pre_scores else None
        avg_post = (
            round(sum(post_scores) / len(post_scores), 1) if post_scores else None
        )
        avg_score = round(sum(all_scores) / len(all_scores), 1) if all_scores else None
        # Paired improvement (students who completed both pre and post)
        user_pre = {}
        user_post = {}
        for a in sorted(attempts, key=lambda x: x.submitted_at or x.id):
            if a.assessment_type == "pre" and a.user_id not in user_pre:
                user_pre[a.user_id] = a.percentage
            if a.assessment_type == "post":
                user_post[a.user_id] = a.percentage
        paired_gains = [
            user_post[uid] - user_pre[uid]
            for uid in user_pre
            if uid in user_post
        ]
        avg_gain = (
            round(sum(paired_gains) / len(paired_gains), 1)
            if paired_gains
            else (
                round(avg_post - avg_pre, 1)
                if avg_pre is not None and avg_post is not None
                else None
            )
        )

        # Feedback
        fb_q = apply_data_scope(
            Feedback.query.filter_by(framework_id=fw.id), Feedback, scope
        )
        if start_dt:
            fb_q = fb_q.filter(Feedback.created_at >= start_dt)
        if end_dt:
            fb_q = fb_q.filter(Feedback.created_at <= end_dt)
        fb_rows = fb_q.all()

        task_diffs = [
            p.difficulty_rating for p in prog_rows if p.difficulty_rating is not None
        ]
        fb_diffs = [f.difficulty_rating for f in fb_rows]
        all_diffs = task_diffs + fb_diffs

        exp_ratings = [f.overall_rating for f in fb_rows]
        avg_experience = (
            round(sum(exp_ratings) / len(exp_ratings), 2) if exp_ratings else None
        )
        avg_difficulty = (
            round(sum(all_diffs) / len(all_diffs), 2) if all_diffs else None
        )

        participant_ids = (
            student_ids_with_progress
            | {a.user_id for a in attempts}
            | {f.user_id for f in fb_rows}
        )

        items.append(
            {
                "framework_id": fw.id,
                "name": fw.name,
                "slug": fw.slug,
                "primary_language": fw.primary_language,
                "difficulty_label": fw.difficulty_label,
                "accent_color": fw.accent_color,
                "icon_key": fw.icon_key,
                "participant_count": len(participant_ids),
                "total_tasks": fw_total_tasks,
                "avg_learning_hours": avg_hours,
                "avg_completion_percentage": avg_completion,
                "avg_assessment_score": avg_score,
                "avg_pre_test_score": avg_pre,
                "avg_post_test_score": avg_post,
                "avg_score_improvement": avg_gain,
                "paired_pre_post_count": len(paired_gains),
                "avg_difficulty_rating": avg_difficulty,
                "avg_experience_rating": avg_experience,
                "feedback_count": len(fb_rows),
                "difficulty_responses": len(all_diffs),
                "recent_feedback": [
                    {
                        "id": f.id,
                        "overall_rating": f.overall_rating,
                        "difficulty_rating": f.difficulty_rating,
                        "learning_experience": f.learning_experience,
                        "challenges_faced": f.challenges_faced or "",
                        "is_demo": f.is_demo,
                        "created_at": (
                            f.created_at.isoformat() if f.created_at else None
                        ),
                    }
                    for f in sorted(
                        fb_rows, key=lambda x: x.created_at or 0, reverse=True
                    )[:3]
                ],
            }
        )

    has_records = any(i["participant_count"] > 0 for i in items)
    return {
        "data_scope": scope,
        "filters": {
            "frameworks": [fw.slug for fw in frameworks],
            "start_date": start_date,
            "end_date": end_date,
        },
        "dataset_info": {
            "real_student_count": real_student_count,
            "demo_student_count": demo_student_count,
            "has_records": has_records,
            "note": (
                "Showing verified actual student records only."
                if scope == "real"
                else (
                    "Showing clearly labelled demonstration dataset for academic visualization preview."
                    if scope == "demo"
                    else "Showing combined actual student records and demonstration dataset."
                )
            ),
        },
        "frameworks": items,
    }
