import { useEffect, useState, useCallback } from 'react';
import { Link } from 'react-router-dom';
import { CheckCircle2, Clock, History } from 'lucide-react';
import { DashboardLayout } from '../layouts/DashboardLayout';
import { LoadingState, ErrorState, EmptyState } from '../components/UIStates';
import api, { getApiError } from '../services/api';
import { formatDateTime, formatDuration } from '../utils/format';

export function ProgressHistoryPage() {
  const [summary, setSummary] = useState(null);
  const [history, setHistory] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const load = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const [sumRes, histRes] = await Promise.all([
        api.get('/progress/summary'),
        api.get('/progress/history'),
      ]);
      setSummary(sumRes.data);
      setHistory(histRes.data);
    } catch (err) {
      setError(getApiError(err));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  return (
    <DashboardLayout
      title="Learning Progress & Session History"
      subtitle="Formula: Progress Percentage = (Completed Tasks ÷ Total Tasks) × 100"
    >
      {loading && <LoadingState message="Loading progress records..." />}
      {!loading && error && <ErrorState message={error} onRetry={load} />}

      {!loading && !error && summary && history && (
        <>
          <div className="grid-4 mb-6">
            <div className="card stat-card animate-enter stagger-1">
              <div className="stat-label">Completed Tasks</div>
              <div className="stat-value">
                {summary.overall.completed_tasks}{' '}
                <span className="text-sm text-muted">
                  / {summary.overall.total_tasks}
                </span>
              </div>
            </div>
            <div className="card stat-card animate-enter stagger-2">
              <div className="stat-label">Pending Tasks</div>
              <div className="stat-value">{summary.overall.pending_tasks}</div>
            </div>
            <div className="card stat-card animate-enter stagger-3">
              <div className="stat-label">Overall Completion</div>
              <div className="stat-value">{summary.overall.progress_percentage}%</div>
            </div>
            <div className="card stat-card animate-enter stagger-4">
              <div className="stat-label">Active Time Logged</div>
              <div className="stat-value">{summary.overall.total_learning_hours}h</div>
            </div>
          </div>

          <div className="card mb-6">
            <h3 style={{ fontSize: 18 }} className="mb-4">Framework Breakdown</h3>
            <div className="table-wrap">
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Framework</th>
                    <th>Completed</th>
                    <th>Pending</th>
                    <th>Progress %</th>
                    <th>Time Logged</th>
                    <th>Avg Difficulty</th>
                  </tr>
                </thead>
                <tbody>
                  {summary.frameworks.map((fw) => (
                    <tr key={fw.framework_id}>
                      <td>
                        <Link
                          to={`/frameworks/${fw.slug}`}
                          className="font-semibold"
                          style={{ color: '#ffffff', textDecoration: 'underline', textUnderlineOffset: 3 }}
                        >
                          {fw.name}
                        </Link>
                      </td>
                      <td className="tabular-nums">{fw.completed_tasks}</td>
                      <td className="tabular-nums">{fw.pending_tasks}</td>
                      <td>
                        <div className="flex items-center gap-2">
                          <div className="progress-track" style={{ maxWidth: 100 }}>
                            <div
                              className="progress-fill"
                              style={{
                                width: `${fw.progress_percentage}%`,
                              }}
                            />
                          </div>
                          <span className="mono text-xs">{fw.progress_percentage}%</span>
                        </div>
                      </td>
                      <td className="tabular-nums">{fw.time_spent_hours}h</td>
                      <td className="tabular-nums">
                        {fw.avg_difficulty_rating !== null
                          ? `${fw.avg_difficulty_rating} / 5`
                          : '—'}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          <div className="card">
            <div className="flex items-center gap-2 mb-4">
              <History size={18} color="#ffffff" />
              <h3 style={{ fontSize: 18 }}>Active Study Session Log</h3>
            </div>
            {history.sessions.length === 0 ? (
              <EmptyState
                icon={Clock}
                title="No learning sessions yet"
                description="Start a practical task timer to record verified active study sessions."
                action={
                  <Link to="/frameworks" className="btn btn-primary btn-sm">
                    Open Frameworks
                  </Link>
                }
              />
            ) : (
              <div className="table-wrap">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Framework</th>
                      <th>Task</th>
                      <th>Status</th>
                      <th>Active Time</th>
                      <th>Started</th>
                    </tr>
                  </thead>
                  <tbody>
                    {history.sessions.map((s) => (
                      <tr key={s.id}>
                        <td>{s.framework_name}</td>
                        <td>{s.task_title}</td>
                        <td>
                          <span
                            className={`badge ${
                              s.status === 'completed'
                                ? 'badge-emerald'
                                : s.status === 'active'
                                ? 'badge-cyan'
                                : 'badge-amber'
                            }`}
                            style={{ textTransform: 'capitalize' }}
                          >
                            {s.status === 'completed' && <CheckCircle2 size={11} />}
                            {s.status}
                          </span>
                        </td>
                        <td className="mono">{formatDuration(s.active_seconds)}</td>
                        <td className="text-xs text-secondary">
                          {formatDateTime(s.started_at)}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </>
      )}
    </DashboardLayout>
  );
}
