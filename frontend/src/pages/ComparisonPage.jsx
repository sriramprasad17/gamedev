import { useEffect, useState, useCallback } from 'react';
import { Bar } from 'react-chartjs-2';
import { Scale, Filter, FlaskConical, Database } from 'lucide-react';
import '../utils/chartSetup';
import { BASE_CHART_OPTIONS, MONO_SERIES } from '../utils/chartSetup';
import { PublicLayout } from '../layouts/PublicLayout';
import { DashboardLayout } from '../layouts/DashboardLayout';
import { FrameworkLogo } from '../components/FrameworkLogo';
import { LoadingState, ErrorState, EmptyState } from '../components/UIStates';
import { useAuth } from '../context/AuthContext';
import api, { getApiError } from '../services/api';

const ALL_SLUGS = [
  { slug: 'unity', name: 'Unity' },
  { slug: 'unreal-engine', name: 'Unreal Engine' },
  { slug: 'godot', name: 'Godot' },
  { slug: 'cocos2d', name: 'Cocos2d' },
];

export function ComparisonPage() {
  const { isAuthenticated } = useAuth();
  const [dataScope, setDataScope] = useState('real');
  const [selectedSlugs, setSelectedSlugs] = useState(ALL_SLUGS.map((s) => s.slug));
  const [startDate, setStartDate] = useState('');
  const [endDate, setEndDate] = useState('');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const fetchComparison = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const params = new URLSearchParams();
      params.set('data_scope', dataScope);
      if (selectedSlugs.length > 0 && selectedSlugs.length < 4) {
        params.set('frameworks', selectedSlugs.join(','));
      }
      if (startDate) params.set('start_date', startDate);
      if (endDate) params.set('end_date', endDate);
      const res = await api.get(`/analytics/comparison?${params.toString()}`);
      setResult(res.data);
    } catch (err) {
      setError(getApiError(err));
    } finally {
      setLoading(false);
    }
  }, [dataScope, selectedSlugs, startDate, endDate]);

  useEffect(() => {
    fetchComparison();
  }, [fetchComparison]);

  const toggleSlug = (slug) => {
    setSelectedSlugs((prev) =>
      prev.includes(slug)
        ? prev.length > 1
          ? prev.filter((s) => s !== slug)
          : prev
        : [...prev, slug]
    );
  };

  const items = result?.frameworks || [];
  const hasRecords = Boolean(result?.dataset_info?.has_records);
  const labels = items.map((i) => i.name);
  const colors = items.map((_, idx) => MONO_SERIES[idx % MONO_SERIES.length]);

  const content = (
    <div className="flex-col gap-5">
      {/* Objective disclaimer + Data Scope Toggle */}
      <div
        className={`alert ${
          dataScope === 'demo' ? 'alert-warning' : dataScope === 'all' ? 'alert-info' : 'alert-success'
        }`}
        style={{ justifyContent: 'space-between', flexWrap: 'wrap', alignItems: 'center' }}
      >
        <div className="flex items-center gap-2">
          {dataScope === 'demo' ? <FlaskConical size={16} /> : <Database size={16} />}
          <span>
            <strong>
              {dataScope === 'real'
                ? 'Actual Student Records'
                : dataScope === 'demo'
                ? 'DEMONSTRATION DATASET'
                : 'Combined (Actual + Demo)'}
              :
            </strong>{' '}
            {result?.dataset_info?.note ||
              'Data is presented objectively without declaring a single best framework.'}
          </span>
        </div>
        <div className="flex gap-2 flex-wrap">
          {[
            { id: 'real', label: 'Actual Student Data' },
            { id: 'demo', label: 'Demo Dataset' },
            { id: 'all', label: 'Combined' },
          ].map((opt) => (
            <button
              key={opt.id}
              onClick={() => setDataScope(opt.id)}
              className={`btn btn-sm ${
                dataScope === opt.id ? 'btn-primary' : 'btn-secondary'
              }`}
            >
              {opt.label}
            </button>
          ))}
        </div>
      </div>

      {/* Filters */}
      <div className="card">
        <div className="flex items-center justify-between flex-wrap gap-4">
          <div className="flex items-center gap-2 flex-wrap">
            <span className="text-xs text-muted flex items-center gap-1" style={{ marginRight: 6 }}>
              <Filter size={13} /> Frameworks:
            </span>
            {ALL_SLUGS.map((fw) => (
              <button
                key={fw.slug}
                onClick={() => toggleSlug(fw.slug)}
                className={`btn btn-sm ${
                  selectedSlugs.includes(fw.slug) ? 'btn-secondary' : 'btn-ghost'
                }`}
                style={{
                  borderColor: selectedSlugs.includes(fw.slug)
                    ? 'var(--border-glow)'
                    : 'var(--border-subtle)',
                }}
              >
                {fw.name}
              </button>
            ))}
          </div>
          <div className="flex items-center gap-2 flex-wrap">
            <input
              type="date"
              className="input"
              style={{ width: 'auto', padding: '6px 10px', fontSize: 13 }}
              value={startDate}
              onChange={(e) => setStartDate(e.target.value)}
              aria-label="Start date"
            />
            <span className="text-xs text-muted">to</span>
            <input
              type="date"
              className="input"
              style={{ width: 'auto', padding: '6px 10px', fontSize: 13 }}
              value={endDate}
              onChange={(e) => setEndDate(e.target.value)}
              aria-label="End date"
            />
            {(startDate || endDate) && (
              <button
                className="btn btn-ghost btn-sm"
                onClick={() => {
                  setStartDate('');
                  setEndDate('');
                }}
              >
                Clear
              </button>
            )}
          </div>
        </div>
      </div>

      {loading && <LoadingState message="Aggregating comparison metrics..." />}
      {!loading && error && <ErrorState message={error} onRetry={fetchComparison} />}

      {!loading && !error && !hasRecords && (
        <EmptyState
          icon={Scale}
          title={
            dataScope === 'real'
              ? 'No actual student research records yet'
              : 'No records match the selected date range'
          }
          description={
            dataScope === 'real'
              ? `Real student accounts found: ${
                  result?.dataset_info?.real_student_count ?? 0
                }. Once students complete tasks or assessments, objective results appear here. You can preview the clearly labelled demonstration dataset (${
                  result?.dataset_info?.demo_student_count ?? 0
                } synthetic learners) below.`
              : 'Try broadening your date filter or selecting more frameworks.'
          }
          action={
            dataScope === 'real' ? (
              <button className="btn btn-primary btn-sm" onClick={() => setDataScope('demo')}>
                Preview Demo Dataset
              </button>
            ) : null
          }
        />
      )}

      {!loading && !error && hasRecords && (
        <>
          {/* Summary Table */}
          <div className="card">
            <h3 style={{ fontSize: 18 }} className="mb-4">
              Objective Side-by-Side Comparison Metrics
            </h3>
            <div className="table-wrap">
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Framework</th>
                    <th>Participants</th>
                    <th>Avg Completion</th>
                    <th>Avg Learning Time</th>
                    <th>Avg Pre-Test</th>
                    <th>Avg Post-Test</th>
                    <th>Improvement</th>
                    <th>Avg Difficulty</th>
                    <th>Experience</th>
                  </tr>
                </thead>
                <tbody>
                  {items.map((fw) => (
                    <tr key={fw.framework_id}>
                      <td>
                        <div className="flex items-center gap-2">
                          <FrameworkLogo slug={fw.slug} size={28} />
                          <div>
                            <div className="font-semibold">{fw.name}</div>
                            <div className="text-xs text-muted">{fw.primary_language}</div>
                          </div>
                        </div>
                      </td>
                      <td className="tabular-nums">{fw.participant_count}</td>
                      <td className="mono">
                        {fw.avg_completion_percentage !== null
                          ? `${fw.avg_completion_percentage}%`
                          : '—'}
                      </td>
                      <td className="mono">
                        {fw.avg_learning_hours !== null
                          ? `${fw.avg_learning_hours}h`
                          : '—'}
                      </td>
                      <td className="mono">
                        {fw.avg_pre_test_score !== null ? `${fw.avg_pre_test_score}%` : '—'}
                      </td>
                      <td className="mono">
                        {fw.avg_post_test_score !== null ? `${fw.avg_post_test_score}%` : '—'}
                      </td>
                      <td className="mono">
                        {fw.avg_score_improvement !== null ? (
                          <span style={{ color: fw.avg_score_improvement >= 0 ? '#ffffff' : '#a1a1aa' }}>
                            {fw.avg_score_improvement >= 0 ? '+' : ''}
                            {fw.avg_score_improvement}%
                          </span>
                        ) : (
                          '—'
                        )}
                      </td>
                      <td className="mono">
                        {fw.avg_difficulty_rating !== null
                          ? `${fw.avg_difficulty_rating}/5`
                          : '—'}
                      </td>
                      <td className="mono">
                        {fw.avg_experience_rating !== null
                          ? `${fw.avg_experience_rating}/5`
                          : '—'}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <p className="text-xs text-muted mt-3">
              Note: Each framework excels in different project contexts. These figures reflect
              collected participant observations without ranking one engine as universally best.
            </p>
          </div>

          {/* Comparison Charts */}
          <div className="grid-2">
            <div className="card">
              <h3 style={{ fontSize: 16 }} className="mb-3">
                Average Task Completion (%)
              </h3>
              <div style={{ height: 270 }}>
                <Bar
                  data={{
                    labels,
                    datasets: [
                      {
                        label: 'Avg Completion %',
                        data: items.map((i) => i.avg_completion_percentage ?? 0),
                        backgroundColor: colors,
                        borderRadius: 6,
                      },
                    ],
                  }}
                  options={{
                    ...BASE_CHART_OPTIONS,
                    scales: {
                      ...BASE_CHART_OPTIONS.scales,
                      y: { ...BASE_CHART_OPTIONS.scales.y, max: 100 },
                    },
                  }}
                />
              </div>
            </div>

            <div className="card">
              <h3 style={{ fontSize: 16 }} className="mb-3">
                Average Pre-Test vs Post-Test Score (%)
              </h3>
              <div style={{ height: 270 }}>
                <Bar
                  data={{
                    labels,
                    datasets: [
                      {
                        label: 'Pre-Test %',
                        data: items.map((i) => i.avg_pre_test_score ?? 0),
                        backgroundColor: '#71717a',
                        borderRadius: 6,
                      },
                      {
                        label: 'Post-Test %',
                        data: items.map((i) => i.avg_post_test_score ?? 0),
                        backgroundColor: '#ffffff',
                        borderRadius: 6,
                      },
                    ],
                  }}
                  options={{
                    ...BASE_CHART_OPTIONS,
                    scales: {
                      ...BASE_CHART_OPTIONS.scales,
                      y: { ...BASE_CHART_OPTIONS.scales.y, max: 100 },
                    },
                  }}
                />
              </div>
            </div>

            <div className="card">
              <h3 style={{ fontSize: 16 }} className="mb-3">
                Average Learning Hours
              </h3>
              <div style={{ height: 270 }}>
                <Bar
                  data={{
                    labels,
                    datasets: [
                      {
                        label: 'Avg Hours',
                        data: items.map((i) => i.avg_learning_hours ?? 0),
                        backgroundColor: colors,
                        borderRadius: 6,
                      },
                    ],
                  }}
                  options={BASE_CHART_OPTIONS}
                />
              </div>
            </div>

            <div className="card">
              <h3 style={{ fontSize: 16 }} className="mb-3">
                Difficulty vs Experience Rating (1–5)
              </h3>
              <div style={{ height: 270 }}>
                <Bar
                  data={{
                    labels,
                    datasets: [
                      {
                        label: 'Avg Difficulty (1–5)',
                        data: items.map((i) => i.avg_difficulty_rating ?? 0),
                        backgroundColor: '#71717a',
                        borderRadius: 6,
                      },
                      {
                        label: 'Avg Experience (1–5)',
                        data: items.map((i) => i.avg_experience_rating ?? 0),
                        backgroundColor: '#e4e4e7',
                        borderRadius: 6,
                      },
                    ],
                  }}
                  options={{
                    ...BASE_CHART_OPTIONS,
                    scales: {
                      ...BASE_CHART_OPTIONS.scales,
                      y: { ...BASE_CHART_OPTIONS.scales.y, max: 5 },
                    },
                  }}
                />
              </div>
            </div>
          </div>

          {/* Student Feedback Snapshot */}
          <div className="card">
            <h3 style={{ fontSize: 18 }} className="mb-4">
              Qualitative Feedback Excerpts
            </h3>
            <div className="grid-2">
              {items.map((fw) => (
                <div
                  key={fw.framework_id}
                  style={{
                    padding: 16,
                    borderRadius: 'var(--radius-md)',
                    background: 'var(--bg-surface-elevated)',
                    border: '1px solid var(--border-subtle)',
                  }}
                >
                  <div className="flex items-center justify-between mb-3">
                    <strong style={{ color: '#fafafa' }}>{fw.name}</strong>
                    <span className="badge badge-muted">{fw.feedback_count} responses</span>
                  </div>
                  {fw.recent_feedback.length === 0 ? (
                    <p className="text-xs text-muted">No qualitative comments yet.</p>
                  ) : (
                    <div className="flex-col gap-3">
                      {fw.recent_feedback.map((fb) => (
                        <div key={fb.id} className="text-xs" style={{ borderLeft: '2px solid rgba(255,255,255,0.4)', paddingLeft: 10 }}>
                          <p style={{ color: '#e4e4e7' }}>“{fb.learning_experience}”</p>
                          <div className="text-muted mt-1" style={{ marginTop: 4 }}>
                            Exp {fb.overall_rating}/5 · Diff {fb.difficulty_rating}/5
                            {fb.is_demo && ' · Demo'}
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        </>
      )}
    </div>
  );

  if (isAuthenticated) {
    return (
      <DashboardLayout
        title="Framework Comparison Dashboard"
        subtitle="Objective research comparison across Unity, Unreal Engine, Godot, and Cocos2d."
      >
        {content}
      </DashboardLayout>
    );
  }

  return (
    <PublicLayout>
      <div className="container" style={{ padding: '44px 20px' }}>
        <div className="mb-6">
          <h1 style={{ fontSize: 32 }}>Framework Comparison Dashboard</h1>
          <p className="mt-2">
            Objective research metrics across Unity, Unreal Engine, Godot, and Cocos2d.
          </p>
        </div>
        {content}
      </div>
    </PublicLayout>
  );
}
