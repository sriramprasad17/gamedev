import { useEffect, useState, useRef, useCallback } from 'react';
import { Link, useParams } from 'react-router-dom';
import {
  ArrowLeft,
  Play,
  Pause,
  CheckCircle2,
  Clock,
  ListChecks,
  Target,
  Send,
} from 'lucide-react';
import { DashboardLayout } from '../layouts/DashboardLayout';
import { LoadingState, ErrorState } from '../components/UIStates';
import api, { getApiError } from '../services/api';
import { formatDuration } from '../utils/format';

export function TaskDetailPage() {
  const { slug, taskId } = useParams();
  const [task, setTask] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [feedbackMsg, setFeedbackMsg] = useState({ type: '', text: '' });

  // Active session timer state (ONLY ticks while running AND tab visible)
  const [sessionId, setSessionId] = useState(null);
  const [sessionStatus, setSessionStatus] = useState('idle'); // idle | active | paused | completed
  const [savedSeconds, setSavedSeconds] = useState(0);
  const [unsyncedSeconds, setUnsyncedSeconds] = useState(0);
  const [autoPausedNote, setAutoPausedNote] = useState('');

  // Submission state
  const [difficultyRating, setDifficultyRating] = useState(3);
  const [submissionNotes, setSubmissionNotes] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const unsyncedRef = useRef(0);
  const sessionIdRef = useRef(null);
  const statusRef = useRef('idle');

  useEffect(() => {
    unsyncedRef.current = unsyncedSeconds;
  }, [unsyncedSeconds]);
  useEffect(() => {
    sessionIdRef.current = sessionId;
  }, [sessionId]);
  useEffect(() => {
    statusRef.current = sessionStatus;
  }, [sessionStatus]);

  const loadTask = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const res = await api.get(`/tasks/${taskId}`);
      const t = res.data.task;
      setTask(t);
      setSavedSeconds(t.progress?.time_spent_seconds || 0);
      setUnsyncedSeconds(0);
      if (t.progress?.difficulty_rating) {
        setDifficultyRating(t.progress.difficulty_rating);
      }
      if (t.progress?.submission_notes) {
        setSubmissionNotes(t.progress.submission_notes);
      }
      if (t.active_session) {
        setSessionId(t.active_session.id);
        setSessionStatus(t.active_session.status === 'active' ? 'active' : 'paused');
      } else if (t.progress?.status === 'completed') {
        setSessionStatus('completed');
      } else {
        setSessionStatus('idle');
      }
    } catch (err) {
      setError(getApiError(err));
    } finally {
      setLoading(false);
    }
  }, [taskId]);

  useEffect(() => {
    loadTask();
  }, [loadTask]);

  const sendHeartbeat = useCallback(async () => {
    const sid = sessionIdRef.current;
    const delta = unsyncedRef.current;
    if (!sid || statusRef.current !== 'active' || delta <= 0) return;
    try {
      const res = await api.post(`/sessions/${sid}/heartbeat`, {
        delta_seconds: delta,
      });
      setSavedSeconds(res.data.total_task_seconds);
      setUnsyncedSeconds(0);
    } catch {
      // Keep unsyncedSeconds to retry cleanly
    }
  }, []);

  const handlePause = useCallback(
    async (reason = '') => {
      const sid = sessionIdRef.current;
      if (!sid) return;
      const delta = unsyncedRef.current;
      try {
        const res = await api.post(`/sessions/${sid}/pause`, {
          delta_seconds: delta,
        });
        setSavedSeconds(res.data.total_task_seconds);
        setUnsyncedSeconds(0);
        setSessionStatus('paused');
        if (reason) setAutoPausedNote(reason);
      } catch (err) {
        setFeedbackMsg({ type: 'error', text: getApiError(err) });
      }
    },
    []
  );

  // 1-second timer tick ONLY when active and tab is visible
  useEffect(() => {
    if (sessionStatus !== 'active') return;
    const tick = setInterval(() => {
      if (document.visibilityState === 'visible') {
        setUnsyncedSeconds((prev) => prev + 1);
      }
    }, 1000);
    return () => clearInterval(tick);
  }, [sessionStatus]);

  // Send verified heartbeat pulse every 15 seconds while active
  useEffect(() => {
    if (sessionStatus !== 'active') return;
    const hb = setInterval(() => {
      if (document.visibilityState === 'visible' && unsyncedRef.current >= 10) {
        sendHeartbeat();
      }
    }, 15000);
    return () => clearInterval(hb);
  }, [sessionStatus, sendHeartbeat]);

  // Pause session automatically if student switches browser tab away
  useEffect(() => {
    const onVisibilityChange = () => {
      if (document.visibilityState === 'hidden' && statusRef.current === 'active') {
        handlePause('Timer auto-paused because you switched away from this tab.');
      }
    };
    document.addEventListener('visibilitychange', onVisibilityChange);
    return () => document.removeEventListener('visibilitychange', onVisibilityChange);
  }, [handlePause]);

  const handleStart = async () => {
    setFeedbackMsg({ type: '', text: '' });
    setAutoPausedNote('');
    try {
      const res = await api.post(`/tasks/${taskId}/start`);
      setSessionId(res.data.session.id);
      setSessionStatus('active');
      setTask((prev) => ({
        ...prev,
        progress: res.data.progress,
      }));
      setFeedbackMsg({
        type: 'info',
        text: 'Active task timer started. Time pauses automatically if you switch tabs.',
      });
    } catch (err) {
      setFeedbackMsg({ type: 'error', text: getApiError(err) });
    }
  };

  const handleResume = async () => {
    if (!sessionId) return handleStart();
    setAutoPausedNote('');
    try {
      await api.post(`/sessions/${sessionId}/resume`);
      setSessionStatus('active');
    } catch (err) {
      setFeedbackMsg({ type: 'error', text: getApiError(err) });
    }
  };

  const handleComplete = async (e) => {
    e.preventDefault();
    setFeedbackMsg({ type: '', text: '' });
    if (!difficultyRating || difficultyRating < 1 || difficultyRating > 5) {
      setFeedbackMsg({ type: 'error', text: 'Please select a difficulty rating (1–5).' });
      return;
    }
    setSubmitting(true);
    try {
      const res = await api.post(`/tasks/${taskId}/complete`, {
        difficulty_rating: Number(difficultyRating),
        submission_notes: submissionNotes.trim(),
        final_active_delta_seconds: unsyncedRef.current,
      });
      setUnsyncedSeconds(0);
      setSavedSeconds(res.data.progress.time_spent_seconds);
      setSessionStatus('completed');
      setSessionId(null);
      setTask((prev) => ({ ...prev, progress: res.data.progress }));
      setFeedbackMsg({
        type: 'success',
        text: `Task completed! Framework progress is now ${res.data.framework_progress_percentage}%.`,
      });
    } catch (err) {
      setFeedbackMsg({ type: 'error', text: getApiError(err) });
    } finally {
      setSubmitting(false);
    }
  };

  const displaySeconds = savedSeconds + unsyncedSeconds;
  const isCompleted = task?.progress?.status === 'completed';

  return (
    <DashboardLayout
      title={task ? `Task ${task.task_number}: ${task.title}` : 'Practical Task'}
      subtitle={task ? `${task.framework_name} · Module ${task.module_number}: ${task.module_title}` : ''}
      actions={
        <Link to={`/frameworks/${slug}`} className="btn btn-secondary btn-sm">
          <ArrowLeft size={14} /> Back to Modules
        </Link>
      }
    >
      {loading && <LoadingState message="Loading practical task..." />}
      {!loading && error && <ErrorState message={error} onRetry={loadTask} />}

      {!loading && !error && task && (
        <>
          {feedbackMsg.text && (
            <div
              className={`alert ${
                feedbackMsg.type === 'success'
                  ? 'alert-success'
                  : feedbackMsg.type === 'info'
                  ? 'alert-info'
                  : 'alert-error'
              } mb-4`}
            >
              {feedbackMsg.text}
            </div>
          )}

          {autoPausedNote && (
            <div className="alert alert-warning mb-4">{autoPausedNote}</div>
          )}

          <div className="grid-2" style={{ alignItems: 'start', gridTemplateColumns: '1.35fr 1fr' }}>
            {/* Instructions */}
            <div className="flex-col gap-5">
              <div className="card">
                <div className="flex items-center justify-between flex-wrap gap-2 mb-4">
                  <div className="flex items-center gap-2">
                    <span className="badge badge-blue">Practical Task #{task.task_number}</span>
                    <span className="badge badge-muted">
                      <Clock size={11} /> ~{task.estimated_minutes} min est.
                    </span>
                  </div>
                  <span
                    className={`badge ${
                      isCompleted
                        ? 'badge-emerald'
                        : sessionStatus === 'active'
                        ? 'badge-cyan'
                        : 'badge-muted'
                    }`}
                  >
                    {isCompleted
                      ? 'Completed'
                      : sessionStatus === 'active'
                      ? 'In Progress (Timer Live)'
                      : task.progress?.status === 'in_progress'
                      ? 'In Progress (Paused)'
                      : 'Not Started'}
                  </span>
                </div>

                <h2 style={{ fontSize: 20 }}>Instructions</h2>
                <p className="mt-2" style={{ color: '#cbd5e1' }}>
                  {task.instructions}
                </p>

                <div className="mt-5" style={{ marginTop: 22 }}>
                  <div className="flex items-center gap-2 font-semibold text-sm mb-3">
                    <ListChecks size={16} color="#ffffff" /> Step-by-Step Checklist
                  </div>
                  <ol
                    style={{
                      margin: 0,
                      paddingLeft: 20,
                      display: 'flex',
                      flexDirection: 'column',
                      gap: 10,
                      color: '#cbd5e1',
                      fontSize: 14,
                    }}
                  >
                    {task.steps.map((step, i) => (
                      <li key={i}>{step}</li>
                    ))}
                  </ol>
                </div>

                <div
                  className="mt-6"
                  style={{
                    padding: 14,
                    borderRadius: 'var(--radius-md)',
                    background: 'rgba(255, 255, 255, 0.04)',
                    border: '1px solid rgba(255, 255, 255, 0.16)',
                  }}
                >
                  <div className="flex items-center gap-2 text-xs font-semibold mb-1" style={{ color: '#ffffff' }}>
                    <Target size={14} /> Expected Outcome
                  </div>
                  <p className="text-sm" style={{ color: '#e4e4e7' }}>
                    {task.expected_outcome}
                  </p>
                </div>
              </div>
            </div>

            {/* Active Session Timer + Completion Submission */}
            <div className="flex-col gap-5">
              <div
                className="card"
                style={{
                  borderColor:
                    sessionStatus === 'active'
                      ? 'rgba(255,255,255,0.5)'
                      : 'var(--border-subtle)',
                  boxShadow:
                    sessionStatus === 'active'
                      ? '0 0 0 1px rgba(255,255,255,0.18), 0 12px 32px rgba(255,255,255,0.06)'
                      : undefined,
                }}
              >
                <div className="flex justify-between items-center mb-3">
                  <span className="text-xs font-semibold text-secondary" style={{ textTransform: 'uppercase', letterSpacing: '0.06em' }}>
                    Active Session Timer
                  </span>
                  <span
                    className={`badge ${
                      sessionStatus === 'active'
                        ? 'badge-emerald'
                        : sessionStatus === 'paused'
                        ? 'badge-amber'
                        : isCompleted
                        ? 'badge-emerald'
                        : 'badge-muted'
                    }`}
                  >
                    {sessionStatus === 'active' && (
                      <span
                        className="live-dot"
                        style={{ background: '#050505', boxShadow: 'none' }}
                      />
                    )}
                    {sessionStatus === 'active'
                      ? 'Recording'
                      : sessionStatus === 'paused'
                      ? 'Paused'
                      : isCompleted
                      ? 'Finished'
                      : 'Idle'}
                  </span>
                </div>

                <div
                  className="mono tabular-nums"
                  style={{
                    fontSize: 40,
                    fontWeight: 700,
                    color: sessionStatus === 'active' ? '#ffffff' : '#d4d4d8',
                    letterSpacing: '0.04em',
                    padding: '10px 0',
                  }}
                >
                  {formatDuration(displaySeconds)}
                </div>

                <p className="text-xs text-muted mb-4">
                  Opening this page does not start or complete the task. Click{' '}
                  <strong>Start Task</strong> to log active session time; the timer
                  auto-pauses when you switch tabs.
                </p>

                <div className="flex gap-2 flex-wrap">
                  {sessionStatus === 'idle' && (
                    <button className="btn btn-primary w-full" onClick={handleStart}>
                      <Play size={16} /> Start Task &amp; Timer
                    </button>
                  )}
                  {sessionStatus === 'active' && (
                    <button
                      className="btn btn-secondary w-full"
                      onClick={() => handlePause('Timer paused manually.')}
                    >
                      <Pause size={16} /> Pause Timer
                    </button>
                  )}
                  {sessionStatus === 'paused' && (
                    <button className="btn btn-primary w-full" onClick={handleResume}>
                      <Play size={16} /> Resume Timer
                    </button>
                  )}
                  {sessionStatus === 'completed' && (
                    <button className="btn btn-secondary btn-sm w-full" onClick={handleStart}>
                      <Play size={14} /> Log Additional Practice Session
                    </button>
                  )}
                </div>
              </div>

              <div className="card">
                <div className="flex items-center gap-2 mb-3">
                  <CheckCircle2 size={18} color="#ffffff" />
                  <h3 style={{ fontSize: 18 }}>
                    {isCompleted ? 'Update Completion Record' : 'Submit Task Completion'}
                  </h3>
                </div>

                <form onSubmit={handleComplete} className="flex-col gap-4">
                  <div className="form-group">
                    <label className="form-label">
                      Perceived Difficulty Rating (1 = Very Easy, 5 = Very Hard)
                    </label>
                    <div className="flex gap-2">
                      {[1, 2, 3, 4, 5].map((num) => (
                        <button
                          key={num}
                          type="button"
                          onClick={() => setDifficultyRating(num)}
                          className={`btn btn-sm ${
                            Number(difficultyRating) === num
                              ? 'btn-primary'
                              : 'btn-secondary'
                          }`}
                          style={{ flex: 1 }}
                        >
                          {num}
                        </button>
                      ))}
                    </div>
                  </div>

                  <div className="form-group">
                    <label className="form-label" htmlFor="task-notes">
                      Completion Notes / Observations
                    </label>
                    <textarea
                      id="task-notes"
                      className="textarea"
                      placeholder={
                        task.submission_prompt ||
                        'Briefly summarize what you built and any hurdles you encountered...'
                      }
                      value={submissionNotes}
                      onChange={(e) => setSubmissionNotes(e.target.value)}
                    />
                  </div>

                  <button
                    type="submit"
                    className="btn btn-success w-full"
                    disabled={submitting}
                  >
                    <Send size={15} />
                    {submitting
                      ? 'Saving...'
                      : isCompleted
                      ? 'Save Updated Reflection'
                      : 'Mark Task as Completed'}
                  </button>
                </form>
              </div>
            </div>
          </div>
        </>
      )}
    </DashboardLayout>
  );
}
