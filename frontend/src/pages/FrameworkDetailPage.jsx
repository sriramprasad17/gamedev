import { useEffect, useState, useCallback } from 'react';
import { Link, useParams } from 'react-router-dom';
import {
  ArrowLeft,
  ArrowRight,
  CheckCircle2,
  Clock,
  BookOpen,
  ExternalLink,
  ClipboardCheck,
  Target,
  PlayCircle,
} from 'lucide-react';
import { DashboardLayout } from '../layouts/DashboardLayout';
import { FrameworkLogo } from '../components/FrameworkLogo';
import { LoadingState, ErrorState } from '../components/UIStates';
import api, { getApiError } from '../services/api';

export function FrameworkDetailPage() {
  const { slug } = useParams();
  const [framework, setFramework] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const load = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const res = await api.get(`/frameworks/${slug}`);
      setFramework(res.data.framework);
    } catch (err) {
      setError(getApiError(err));
    } finally {
      setLoading(false);
    }
  }, [slug]);

  useEffect(() => {
    load();
  }, [load]);

  const preCount = framework?.assessment_summary?.pre_attempts?.length || 0;
  const postCount = framework?.assessment_summary?.post_attempts?.length || 0;
  const latestPre = framework?.assessment_summary?.pre_attempts?.[0];
  const latestPost = framework?.assessment_summary?.post_attempts?.[0];

  return (
    <DashboardLayout
      title={framework ? `${framework.name} Learning Track` : 'Framework Track'}
      subtitle={framework?.tagline}
      actions={
        <Link to="/frameworks" className="btn btn-secondary btn-sm">
          <ArrowLeft size={14} /> All Frameworks
        </Link>
      }
    >
      {loading && <LoadingState message="Loading learning modules..." />}
      {!loading && error && <ErrorState message={error} onRetry={load} />}

      {!loading && !error && framework && (
        <>
          {/* Top Overview & Pre/Post Assessment Links */}
          <div
            className="card mb-6 animate-enter"
            style={{ borderTop: '1px solid rgba(255,255,255,0.28)' }}
          >
            <div className="flex justify-between items-center flex-wrap gap-5">
              <div className="flex items-center gap-4" style={{ maxWidth: 640 }}>
                <FrameworkLogo slug={framework.slug} size={56} />
                <div>
                  <div className="flex items-center gap-2 flex-wrap">
                    <span className="badge badge-muted">{framework.primary_language}</span>
                    <span className="badge badge-muted">{framework.difficulty_label}</span>
                  </div>
                  <p className="text-sm mt-2">{framework.description}</p>
                </div>
              </div>

              <div style={{ minWidth: 220 }}>
                <div className="flex justify-between text-sm mb-2">
                  <span className="text-secondary">Track Progress</span>
                  <strong className="mono" style={{ color: '#ffffff' }}>
                    {framework.overall_progress_percentage}%
                  </strong>
                </div>
                <div className="progress-track">
                  <div
                    className="progress-fill"
                    style={{
                      width: `${framework.overall_progress_percentage}%`,
                    }}
                  />
                </div>
                <div className="text-xs text-muted mt-2">
                  {framework.completed_tasks} of {framework.total_tasks} practical tasks completed
                </div>
              </div>
            </div>

            <div
              className="grid-2 mt-6"
              style={{ borderTop: '1px solid var(--border-subtle)', paddingTop: 18 }}
            >
              <div
                className="flex justify-between items-center flex-wrap gap-3"
                style={{
                  padding: 14,
                  borderRadius: 'var(--radius-md)',
                  background: 'var(--bg-surface-elevated)',
                  border: '1px solid var(--border-subtle)',
                }}
              >
                <div>
                  <div className="flex items-center gap-2 font-semibold text-sm">
                    <ClipboardCheck size={16} color="#ffffff" /> Step 1: Pre-Test Assessment
                  </div>
                  <div className="text-xs text-muted mt-1" style={{ marginTop: 4 }}>
                    {preCount > 0
                      ? `Completed (${preCount} attempt${preCount > 1 ? 's' : ''}) · Latest: ${latestPre.percentage}%`
                      : 'Measure your baseline knowledge before starting modules.'}
                  </div>
                </div>
                <Link
                  to={`/assessments/${framework.slug}/pre`}
                  className="btn btn-secondary btn-sm"
                >
                  {preCount > 0 ? 'Retake Pre-Test' : 'Start Pre-Test'}
                </Link>
              </div>

              <div
                className="flex justify-between items-center flex-wrap gap-3"
                style={{
                  padding: 14,
                  borderRadius: 'var(--radius-md)',
                  background: 'var(--bg-surface-elevated)',
                  border: '1px solid var(--border-subtle)',
                }}
              >
                <div>
                  <div className="flex items-center gap-2 font-semibold text-sm">
                    <ClipboardCheck size={16} color="#ffffff" /> Final Step: Post-Test Assessment
                  </div>
                  <div className="text-xs text-muted mt-1" style={{ marginTop: 4 }}>
                    {postCount > 0
                      ? `Completed (${postCount} attempt${postCount > 1 ? 's' : ''}) · Latest: ${latestPost.percentage}%`
                      : 'Complete after finishing modules to measure improvement.'}
                  </div>
                </div>
                <Link
                  to={`/assessments/${framework.slug}/post`}
                  className="btn btn-primary btn-sm"
                >
                  {postCount > 0 ? 'Retake Post-Test' : 'Start Post-Test'}
                </Link>
              </div>
            </div>
          </div>

          {/* 5 Learning Modules */}
          <h2 style={{ fontSize: 21 }} className="mb-4">
            Five Beginner Learning Modules &amp; Practical Tasks
          </h2>

          <div className="flex-col gap-5">
            {framework.modules.map((mod) => {
              const task = mod.tasks?.[0];
              const status = task?.progress?.status || 'not_started';
              return (
                <div
                  key={mod.id}
                  className="card"
                  style={{
                    borderLeft: `2px solid ${
                      status === 'completed'
                        ? '#ffffff'
                        : status === 'in_progress'
                        ? '#a1a1aa'
                        : 'rgba(255,255,255,0.16)'
                    }`,
                  }}
                >
                  <div className="flex justify-between items-start flex-wrap gap-3">
                    <div>
                      <div className="flex items-center gap-2 flex-wrap mb-2">
                        <span className="badge badge-blue">Module {mod.module_number}</span>
                        <span className="badge badge-muted" style={{ textTransform: 'capitalize' }}>
                          {mod.difficulty_level}
                        </span>
                        <span className="badge badge-muted">
                          <Clock size={11} /> ~{mod.estimated_minutes} min
                        </span>
                        {status === 'completed' && (
                          <span className="badge badge-emerald">
                            <CheckCircle2 size={11} /> Completed
                          </span>
                        )}
                        {status === 'in_progress' && (
                          <span className="badge badge-cyan">
                            <PlayCircle size={11} /> In Progress
                          </span>
                        )}
                      </div>
                      <h3 style={{ fontSize: 20 }}>{mod.title}</h3>
                      <p className="text-sm mt-2" style={{ maxWidth: 780 }}>
                        {mod.description}
                      </p>
                    </div>
                  </div>

                  <div className="grid-2 mt-4" style={{ gap: 16 }}>
                    <div
                      style={{
                        padding: 14,
                        background: 'var(--bg-surface-elevated)',
                        borderRadius: 'var(--radius-md)',
                        border: '1px solid var(--border-subtle)',
                      }}
                    >
                      <div className="flex items-center gap-2 text-xs font-semibold mb-2" style={{ color: '#e2e8f0' }}>
                        <Target size={14} color="#ffffff" /> Learning Objectives
                      </div>
                      <ul
                        style={{
                          margin: 0,
                          paddingLeft: 18,
                          color: '#94a3b8',
                          fontSize: 13,
                          display: 'flex',
                          flexDirection: 'column',
                          gap: 5,
                        }}
                      >
                        {mod.objectives.map((obj, i) => (
                          <li key={i}>{obj}</li>
                        ))}
                      </ul>
                    </div>

                    <div
                      style={{
                        padding: 14,
                        background: 'var(--bg-surface-elevated)',
                        borderRadius: 'var(--radius-md)',
                        border: '1px solid var(--border-subtle)',
                      }}
                    >
                      <div className="flex items-center gap-2 text-xs font-semibold mb-2" style={{ color: '#e2e8f0' }}>
                        <BookOpen size={14} color="#ffffff" /> Learning Materials
                      </div>
                      <div className="flex-col gap-2">
                        {mod.learning_materials.map((mat, i) => (
                          <div key={i} className="text-xs">
                            <div className="flex items-center gap-2">
                              <strong style={{ color: '#cbd5e1' }}>{mat.title}</strong>
                              <span className="badge badge-muted" style={{ padding: '1px 6px', fontSize: 10 }}>
                                {mat.type}
                              </span>
                              {mat.url && (
                                <a
                                  href={mat.url}
                                  target="_blank"
                                  rel="noreferrer"
                                  style={{ color: '#fafafa', textDecoration: 'underline', display: 'inline-flex', alignItems: 'center', gap: 2 }}
                                >
                                  Docs <ExternalLink size={10} />
                                </a>
                              )}
                            </div>
                            <div className="text-muted" style={{ marginTop: 2 }}>
                              {mat.summary}
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                  </div>

                  <div
                    className="flex justify-between items-center flex-wrap gap-3 mt-4"
                    style={{
                      padding: '12px 14px',
                      background: 'rgba(255, 255, 255, 0.04)',
                      border: '1px solid rgba(255, 255, 255, 0.14)',
                      borderRadius: 'var(--radius-md)',
                    }}
                  >
                    <div>
                      <div className="text-xs text-muted">Expected Outcome</div>
                      <div className="text-sm" style={{ color: '#e2e8f0' }}>
                        {mod.expected_outcome}
                      </div>
                    </div>

                    {task && (
                      <Link
                        to={`/frameworks/${framework.slug}/tasks/${task.id}`}
                        className={`btn btn-sm ${
                          status === 'completed' ? 'btn-success' : 'btn-primary'
                        }`}
                      >
                        {status === 'completed'
                          ? 'Review Task'
                          : status === 'in_progress'
                          ? 'Resume Task'
                          : 'Open Practical Task'}{' '}
                        <ArrowRight size={14} />
                      </Link>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        </>
      )}
    </DashboardLayout>
  );
}
