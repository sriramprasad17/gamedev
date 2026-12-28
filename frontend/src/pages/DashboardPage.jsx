import { useEffect, useState, useCallback } from 'react';
import { Link } from 'react-router-dom';
import {
  Clock,
  Layers,
  CheckCircle2,
  TrendingUp,
  Award,
  ArrowRight,
  PlayCircle,
  ClipboardCheck,
  Activity,
} from 'lucide-react';
import { DashboardLayout } from '../layouts/DashboardLayout';
import { FrameworkLogo } from '../components/FrameworkLogo';
import { LoadingState, ErrorState, EmptyState } from '../components/UIStates';
import api, { getApiError } from '../services/api';
import { useAuth } from '../context/AuthContext';
import { formatDateTime } from '../utils/format';

export function DashboardPage() {
  const { user } = useAuth();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadDashboard = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const res = await api.get('/analytics/dashboard');
      setData(res.data);
    } catch (err) {
      setError(getApiError(err));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadDashboard();
  }, [loadDashboard]);

  const summary = data?.summary;
  const cont = data?.continue_learning;

  return (
    <DashboardLayout
      title={`Welcome back, ${user?.full_name?.split(' ')[0] || 'Learner'}`}
      subtitle="All metrics below are computed live from your database learning records."
      actions={
        <Link to="/frameworks" className="btn btn-primary btn-sm">
          Browse Frameworks <ArrowRight size={15} />
        </Link>
      }
    >
      {loading && <LoadingState message="Loading your learning dashboard..." />}
      {!loading && error && <ErrorState message={error} onRetry={loadDashboard} />}

      {!loading && !error && summary && (
        <>
          {/* Stat Cards */}
          <div className="grid-4 mb-6">
            <div className="card stat-card animate-enter stagger-1">
              <div className="flex justify-between items-center">
                <div className="stat-icon">
                  <Clock size={19} />
                </div>
                <span className="badge">Verified</span>
              </div>
              <div className="stat-value">{summary.total_learning_hours}h</div>
              <div className="stat-label">Total Learning Hours</div>
            </div>

            <div className="card stat-card animate-enter stagger-2">
              <div className="flex justify-between items-center">
                <div className="stat-icon">
                  <Layers size={19} />
                </div>
                <span className="badge">
                  of {summary.total_frameworks}
                </span>
              </div>
              <div className="stat-value">{summary.frameworks_explored}</div>
              <div className="stat-label">Frameworks Explored</div>
            </div>

            <div className="card stat-card animate-enter stagger-3">
              <div className="flex justify-between items-center">
                <div className="stat-icon">
                  <CheckCircle2 size={19} />
                </div>
                <span className="badge badge-emerald">
                  {summary.completed_tasks}/{summary.total_tasks}
                </span>
              </div>
              <div className="stat-value">{summary.overall_progress_percentage}%</div>
              <div className="stat-label">Overall Progress</div>
            </div>

            <div className="card stat-card animate-enter stagger-4">
              <div className="flex justify-between items-center">
                <div className="stat-icon">
                  <Award size={19} />
                </div>
                <span className="badge">
                  {summary.total_assessments_taken} tests
                </span>
              </div>
              <div className="stat-value">
                {summary.average_assessment_score !== null
                  ? `${summary.average_assessment_score}%`
                  : '—'}
              </div>
              <div className="stat-label">Avg Assessment Score</div>
            </div>
          </div>

          {/* Continue Learning Banner */}
          {cont && (
            <div
              className="card card-interactive mb-6 animate-enter stagger-3"
              style={{
                background: 'linear-gradient(120deg, #111111, #0a0a0a)',
                borderColor: 'rgba(255,255,255,0.22)',
              }}
            >
              <div className="flex justify-between items-center flex-wrap gap-4">
                <div className="flex items-center gap-4">
                  <FrameworkLogo slug={cont.framework_slug} size={50} />
                  <div>
                    <span className="badge badge-cyan mb-2">
                      {cont.reason === 'in_progress'
                        ? 'Resume Active Task'
                        : 'Recommended Next Step'}
                    </span>
                    <h2 style={{ fontSize: 20, marginTop: 4 }}>
                      {cont.framework_name} — Task {cont.task_number}: {cont.task_title}
                    </h2>
                    <p className="text-sm mt-1" style={{ marginTop: 4 }}>
                      Framework progress: {cont.progress_percentage}% complete
                    </p>
                  </div>
                </div>
                <Link
                  to={`/frameworks/${cont.framework_slug}/tasks/${cont.task_id}`}
                  className="btn btn-primary"
                >
                  <PlayCircle size={17} /> Continue Learning
                </Link>
              </div>
            </div>
          )}

          {/* Main Grid: Framework Progress + Recent Activities */}
          <div className="grid-2" style={{ alignItems: 'start' }}>
            <div className="card">
              <div className="flex justify-between items-center mb-4">
                <div className="flex items-center gap-2">
                  <TrendingUp size={18} color="#ffffff" />
                  <h3 style={{ fontSize: 18 }}>Framework-Wise Progress</h3>
                </div>
                <Link to="/analytics" className="text-xs" style={{ color: '#d4d4d8', textDecoration: 'underline', textUnderlineOffset: 3 }}>
                  View Charts →
                </Link>
              </div>

              <div className="flex-col gap-4">
                {data.framework_progress.map((fw) => (
                  <Link
                    key={fw.framework_id}
                    to={`/frameworks/${fw.slug}`}
                    style={{
                      display: 'block',
                      padding: 14,
                      borderRadius: 'var(--radius-md)',
                      background: 'var(--bg-surface-elevated)',
                      border: '1px solid var(--border-subtle)',
                      transition: 'border-color 150ms',
                    }}
                  >
                    <div className="flex justify-between items-center gap-3 mb-2">
                      <div className="flex items-center gap-3">
                        <FrameworkLogo slug={fw.slug} size={32} />
                        <div>
                          <div className="font-semibold text-sm">{fw.name}</div>
                          <div className="text-xs text-muted">
                            {fw.completed_tasks}/{fw.total_tasks} tasks · {fw.learning_hours}h
                          </div>
                        </div>
                      </div>
                      <span
                        className="mono font-semibold text-sm"
                        style={{ color: '#ffffff' }}
                      >
                        {fw.progress_percentage}%
                      </span>
                    </div>
                    <div className="progress-track">
                      <div
                        className="progress-fill"
                        style={{
                          width: `${fw.progress_percentage}%`,
                        }}
                      />
                    </div>
                    <div className="flex gap-3 mt-2 text-xs text-muted">
                      <span>
                        Pre-Test:{' '}
                        <strong style={{ color: '#cbd5e1' }}>
                          {fw.pre_test_score !== null ? `${fw.pre_test_score}%` : 'Pending'}
                        </strong>
                      </span>
                      <span>
                        Post-Test:{' '}
                        <strong style={{ color: '#cbd5e1' }}>
                          {fw.post_test_score !== null ? `${fw.post_test_score}%` : 'Pending'}
                        </strong>
                      </span>
                    </div>
                  </Link>
                ))}
              </div>
            </div>

            <div className="card">
              <div className="flex justify-between items-center mb-4">
                <div className="flex items-center gap-2">
                  <Activity size={18} color="#ffffff" />
                  <h3 style={{ fontSize: 18 }}>Recent Learning Activities</h3>
                </div>
                <Link to="/progress" className="text-xs" style={{ color: '#d4d4d8', textDecoration: 'underline', textUnderlineOffset: 3 }}>
                  Full History →
                </Link>
              </div>

              {data.recent_activities.length === 0 ? (
                <EmptyState
                  icon={ClipboardCheck}
                  title="No activity recorded yet"
                  description="Start a framework pre-test or begin your first practical task to see real-time history appear here."
                  action={
                    <Link to="/frameworks" className="btn btn-primary btn-sm">
                      Choose a Framework
                    </Link>
                  }
                />
              ) : (
                <div className="flex-col gap-3">
                  {data.recent_activities.map((act, idx) => (
                    <div
                      key={`${act.type}-${idx}`}
                      className="flex justify-between items-start gap-3"
                      style={{
                        padding: '12px 14px',
                        borderRadius: 'var(--radius-md)',
                        background: 'var(--bg-surface-elevated)',
                        border: '1px solid var(--border-subtle)',
                      }}
                    >
                      <div>
                        <div className="text-sm font-semibold">{act.title}</div>
                        <div className="text-xs text-secondary mt-1" style={{ marginTop: 2 }}>
                          {act.framework_name} · {act.detail}
                        </div>
                      </div>
                      <span className="text-xs text-muted" style={{ whiteSpace: 'nowrap' }}>
                        {formatDateTime(act.timestamp)}
                      </span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        </>
      )}
    </DashboardLayout>
  );
}
