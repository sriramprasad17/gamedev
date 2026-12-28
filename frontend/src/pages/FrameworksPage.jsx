import { useEffect, useState, useCallback } from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight, Code2, Clock, CheckCircle2, Sparkles } from 'lucide-react';
import { DashboardLayout } from '../layouts/DashboardLayout';
import { FrameworkLogo } from '../components/FrameworkLogo';
import { LoadingState, ErrorState } from '../components/UIStates';
import api, { getApiError } from '../services/api';

export function FrameworksPage() {
  const [frameworks, setFrameworks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const load = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const res = await api.get('/frameworks');
      setFrameworks(res.data.frameworks || []);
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
      title="Select a Game Development Framework"
      subtitle="Each framework includes a Pre-Test, 5 beginner modules, 5 timed practical tasks, and a Post-Test."
    >
      {loading && <LoadingState message="Loading frameworks..." />}
      {!loading && error && <ErrorState message={error} onRetry={load} />}

      {!loading && !error && (
        <div className="grid-2">
          {frameworks.map((fw) => {
            const prog = fw.user_progress;
            const pct = prog?.progress_percentage ?? 0;
            return (
              <div
                key={fw.id}
                className="card card-interactive flex-col justify-between gap-5 animate-enter"
                style={{ borderTop: '1px solid rgba(255,255,255,0.28)' }}
              >
                <div>
                  <div className="flex justify-between items-start gap-3">
                    <div className="flex items-center gap-4">
                      <FrameworkLogo slug={fw.slug} size={52} />
                      <div>
                        <h2 style={{ fontSize: 22 }}>{fw.name}</h2>
                        <div
                          className="text-xs mono mt-1 text-secondary"
                          style={{ marginTop: 3 }}
                        >
                          {fw.primary_language}
                        </div>
                      </div>
                    </div>
                    <span className="badge badge-muted">{fw.difficulty_label}</span>
                  </div>

                  <p className="text-sm mt-4">{fw.description}</p>

                  <div
                    className="flex-col gap-2 mt-4 text-xs"
                    style={{
                      padding: '12px 14px',
                      borderRadius: 'var(--radius-md)',
                      background: 'var(--bg-surface-elevated)',
                      border: '1px solid var(--border-subtle)',
                    }}
                  >
                    <div className="flex items-center gap-2 text-secondary">
                      <Code2 size={14} color="#ffffff" />
                      <span>
                        <strong style={{ color: '#fafafa' }}>Paradigm:</strong> {fw.paradigm}
                      </span>
                    </div>
                    <div className="flex items-center gap-2 text-secondary">
                      <Sparkles size={14} color="#ffffff" />
                      <span>
                        <strong style={{ color: '#fafafa' }}>Best For:</strong> {fw.best_for}
                      </span>
                    </div>
                    <div className="flex items-center gap-2 text-secondary">
                      <Clock size={14} color="#ffffff" />
                      <span>
                        <strong style={{ color: '#fafafa' }}>Beginner Note:</strong>{' '}
                        {fw.learning_curve_note}
                      </span>
                    </div>
                  </div>

                  <div className="mt-4">
                    <div className="flex justify-between text-xs mb-2">
                      <span className="text-secondary">
                        Progress: {prog?.completed_tasks ?? 0} / {fw.task_count} tasks
                      </span>
                      <span className="mono font-semibold" style={{ color: '#ffffff' }}>
                        {pct}%
                      </span>
                    </div>
                    <div className="progress-track">
                      <div
                        className="progress-fill"
                        style={{ width: `${pct}%` }}
                      />
                    </div>
                    <div className="flex gap-2 mt-3 flex-wrap">
                      <span className={`badge ${prog?.pre_test_completed ? 'badge-emerald' : 'badge-muted'}`}>
                        <CheckCircle2 size={11} /> Pre-Test:{' '}
                        {prog?.pre_test_completed ? 'Done' : 'Pending'}
                      </span>
                      <span className={`badge ${prog?.post_test_completed ? 'badge-emerald' : 'badge-muted'}`}>
                        <CheckCircle2 size={11} /> Post-Test:{' '}
                        {prog?.post_test_completed ? 'Done' : 'Pending'}
                      </span>
                      <span className="badge badge-muted">
                        {fw.module_count} Modules · ~{fw.estimated_total_hours}h
                      </span>
                    </div>
                  </div>
                </div>

                <div className="flex gap-2 flex-wrap">
                  <Link
                    to={`/frameworks/${fw.slug}`}
                    className="btn btn-primary"
                    style={{ flex: 1 }}
                  >
                    Start Learning <ArrowRight size={15} />
                  </Link>
                  <Link
                    to={`/assessments/${fw.slug}/pre`}
                    className="btn btn-secondary btn-sm"
                  >
                    Pre-Test
                  </Link>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </DashboardLayout>
  );
}
