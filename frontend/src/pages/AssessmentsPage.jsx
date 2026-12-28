import { useEffect, useState, useCallback } from 'react';
import { Link } from 'react-router-dom';
import { ClipboardCheck, ArrowRight, History } from 'lucide-react';
import { DashboardLayout } from '../layouts/DashboardLayout';
import { FrameworkLogo } from '../components/FrameworkLogo';
import { LoadingState, ErrorState, EmptyState } from '../components/UIStates';
import api, { getApiError } from '../services/api';
import { formatDateTime } from '../utils/format';

export function AssessmentsPage() {
  const [frameworks, setFrameworks] = useState([]);
  const [attempts, setAttempts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const load = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const [fwRes, attRes] = await Promise.all([
        api.get('/frameworks'),
        api.get('/assessments/attempts'),
      ]);
      setFrameworks(fwRes.data.frameworks || []);
      setAttempts(attRes.data.attempts || []);
    } catch (err) {
      setError(getApiError(err));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const getLatest = (slug, type) =>
    attempts.find((a) => a.framework_slug === slug && a.assessment_type === type);

  return (
    <DashboardLayout
      title="Pre-Test & Post-Test Assessments"
      subtitle="Every attempt is preserved with its timestamp — past results are never overwritten."
    >
      {loading && <LoadingState message="Loading assessments..." />}
      {!loading && error && <ErrorState message={error} onRetry={load} />}

      {!loading && !error && (
        <>
          <div className="grid-2 mb-6">
            {frameworks.map((fw) => {
              const latestPre = getLatest(fw.slug, 'pre');
              const latestPost = getLatest(fw.slug, 'post');
              const gain =
                latestPre && latestPost
                  ? (latestPost.percentage - latestPre.percentage).toFixed(1)
                  : null;
              return (
                <div
                  key={fw.id}
                  className="card card-interactive animate-enter"
                  style={{ borderTop: '1px solid rgba(255,255,255,0.28)' }}
                >
                  <div className="flex items-center justify-between gap-3 mb-4">
                    <div className="flex items-center gap-3">
                      <FrameworkLogo slug={fw.slug} size={42} />
                      <div>
                        <h3 style={{ fontSize: 19 }}>{fw.name}</h3>
                        <span className="text-xs text-muted">
                          {fw.pre_test_count} Pre · {fw.post_test_count} Post MCQs
                        </span>
                      </div>
                    </div>
                    {gain !== null && (
                      <span
                        className={`badge ${
                          Number(gain) >= 0 ? 'badge-emerald' : 'badge-rose'
                        }`}
                      >
                        {Number(gain) >= 0 ? '+' : ''}
                        {gain}% gain
                      </span>
                    )}
                  </div>

                  <div className="grid-2" style={{ gap: 12 }}>
                    <div
                      style={{
                        padding: 12,
                        background: 'var(--bg-surface-elevated)',
                        borderRadius: 'var(--radius-md)',
                        border: '1px solid var(--border-subtle)',
                      }}
                    >
                      <div className="text-xs text-muted">Pre-Test (Baseline)</div>
                      <div className="stat-value" style={{ fontSize: 22, marginTop: 4 }}>
                        {latestPre ? `${latestPre.percentage}%` : '—'}
                      </div>
                      <Link
                        to={`/assessments/${fw.slug}/pre`}
                        className="btn btn-secondary btn-sm w-full mt-3"
                      >
                        {latestPre ? 'New Pre-Test Attempt' : 'Take Pre-Test'}{' '}
                        <ArrowRight size={13} />
                      </Link>
                    </div>

                    <div
                      style={{
                        padding: 12,
                        background: 'var(--bg-surface-elevated)',
                        borderRadius: 'var(--radius-md)',
                        border: '1px solid var(--border-subtle)',
                      }}
                    >
                      <div className="text-xs text-muted">Post-Test (Final)</div>
                      <div className="stat-value" style={{ fontSize: 22, marginTop: 4 }}>
                        {latestPost ? `${latestPost.percentage}%` : '—'}
                      </div>
                      <Link
                        to={`/assessments/${fw.slug}/post`}
                        className="btn btn-primary btn-sm w-full mt-3"
                      >
                        {latestPost ? 'New Post-Test Attempt' : 'Take Post-Test'}{' '}
                        <ArrowRight size={13} />
                      </Link>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>

          <div className="card">
            <div className="flex items-center gap-2 mb-4">
              <History size={18} color="#ffffff" />
              <h3 style={{ fontSize: 18 }}>Immutable Assessment Attempt History</h3>
            </div>
            {attempts.length === 0 ? (
              <EmptyState
                icon={ClipboardCheck}
                title="No assessment attempts yet"
                description="Choose a framework Pre-Test above to record your baseline score."
              />
            ) : (
              <div className="table-wrap">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Framework</th>
                      <th>Type</th>
                      <th>Attempt #</th>
                      <th>Score</th>
                      <th>Percentage</th>
                      <th>Submitted</th>
                    </tr>
                  </thead>
                  <tbody>
                    {attempts.map((a) => (
                      <tr key={a.id}>
                        <td className="font-semibold">{a.framework_name}</td>
                        <td>
                          <span
                            className={`badge ${
                              a.assessment_type === 'pre' ? 'badge-blue' : 'badge-emerald'
                            }`}
                          >
                            {a.assessment_type === 'pre' ? 'Pre-Test' : 'Post-Test'}
                          </span>
                        </td>
                        <td className="mono">#{a.attempt_number}</td>
                        <td className="tabular-nums">
                          {a.score} / {a.total_questions}
                        </td>
                        <td className="mono font-semibold">{a.percentage}%</td>
                        <td className="text-xs text-secondary">
                          {formatDateTime(a.submitted_at)}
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
