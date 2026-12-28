import { useEffect, useState, useCallback } from 'react';
import { Link } from 'react-router-dom';
import { Bar, Line } from 'react-chartjs-2';
import { BarChart3 } from 'lucide-react';
import '../utils/chartSetup';
import { BASE_CHART_OPTIONS, MONO_SERIES } from '../utils/chartSetup';
import { DashboardLayout } from '../layouts/DashboardLayout';
import { LoadingState, ErrorState, EmptyState } from '../components/UIStates';
import api, { getApiError } from '../services/api';

export function AnalyticsPage() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const load = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const res = await api.get('/analytics/charts');
      setData(res.data);
    } catch (err) {
      setError(getApiError(err));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const hasData = Boolean(data?.has_data);
  const labels = data?.task_completion?.map((i) => i.name) || [];
  const colors = labels.map((_, idx) => MONO_SERIES[idx % MONO_SERIES.length]);

  const completionData = {
    labels,
    datasets: [
      {
        label: 'Completed Tasks',
        data: data?.task_completion?.map((i) => i.completed) || [],
        backgroundColor: colors,
        borderRadius: 6,
      },
      {
        label: 'Pending Tasks',
        data: data?.task_completion?.map((i) => i.pending) || [],
        backgroundColor: 'rgba(255, 255, 255, 0.12)',
        borderRadius: 6,
      },
    ],
  };

  const hoursData = {
    labels,
    datasets: [
      {
        label: 'Active Hours Logged',
        data: data?.learning_hours?.map((i) => i.hours) || [],
        backgroundColor: colors,
        borderRadius: 6,
      },
    ],
  };

  const assessmentAvgData = {
    labels,
    datasets: [
      {
        label: 'Average Assessment Score (%)',
        data: data?.assessment_comparison?.map((i) => i.average_score ?? 0) || [],
        backgroundColor: '#e4e4e7',
        borderRadius: 6,
      },
    ],
  };

  const prePostData = {
    labels,
    datasets: [
      {
        label: 'Pre-Test Score (%)',
        data: data?.assessment_comparison?.map((i) => i.pre_test_score ?? 0) || [],
        backgroundColor: '#71717a',
        borderRadius: 6,
      },
      {
        label: 'Post-Test Score (%)',
        data: data?.assessment_comparison?.map((i) => i.post_test_score ?? 0) || [],
        backgroundColor: '#ffffff',
        borderRadius: 6,
      },
    ],
  };

  const timelineData = {
    labels: data?.progression_timeline?.map((p) => p.date) || [],
    datasets: [
      {
        label: 'Cumulative Completed Tasks',
        data: data?.progression_timeline?.map((p) => p.cumulative_completed) || [],
        borderColor: '#ffffff',
        backgroundColor: 'rgba(255, 255, 255, 0.1)',
        pointBackgroundColor: '#ffffff',
        fill: true,
        tension: 0.32,
        pointRadius: 4,
      },
    ],
  };

  const difficultyData = {
    labels,
    datasets: [
      {
        label: 'Avg Perceived Difficulty (1–5)',
        data: data?.difficulty_ratings?.map((i) => i.avg_difficulty ?? 0) || [],
        backgroundColor: '#d4d4d8',
        borderRadius: 6,
      },
    ],
  };

  return (
    <DashboardLayout
      title="Learning Progress Analytics"
      subtitle="All six visualizations read exclusively from your real database records — zero hardcoded sample values."
      actions={
        <Link to="/comparison" className="btn btn-secondary btn-sm">
          Cohort Comparison →
        </Link>
      }
    >
      {loading && <LoadingState message="Computing your analytics charts..." />}
      {!loading && error && <ErrorState message={error} onRetry={load} />}

      {!loading && !error && !hasData && (
        <EmptyState
          icon={BarChart3}
          title="Insufficient personal data for charts yet"
          description="Complete at least one Pre-Test, practical task, or framework feedback entry so your real Chart.js visualizations can populate automatically."
          action={
            <div className="flex gap-2 justify-center flex-wrap">
              <Link to="/frameworks" className="btn btn-primary btn-sm">
                Start Learning
              </Link>
              <Link to="/comparison" className="btn btn-secondary btn-sm">
                Explore Demo Cohort Comparison
              </Link>
            </div>
          }
        />
      )}

      {!loading && !error && hasData && (
        <div className="grid-2">
          <div className="card">
            <h3 style={{ fontSize: 17 }} className="mb-3">
              1. Framework-Wise Task Completion
            </h3>
            <div style={{ height: 280 }}>
              <Bar
                data={completionData}
                options={{
                  ...BASE_CHART_OPTIONS,
                  scales: {
                    ...BASE_CHART_OPTIONS.scales,
                    x: { ...BASE_CHART_OPTIONS.scales.x, stacked: true },
                    y: { ...BASE_CHART_OPTIONS.scales.y, stacked: true, suggestedMax: 5 },
                  },
                }}
              />
            </div>
          </div>

          <div className="card">
            <h3 style={{ fontSize: 17 }} className="mb-3">
              2. Learning Hours Comparison
            </h3>
            <div style={{ height: 280 }}>
              <Bar data={hoursData} options={BASE_CHART_OPTIONS} />
            </div>
          </div>

          <div className="card">
            <h3 style={{ fontSize: 17 }} className="mb-3">
              3. Assessment Score Comparison (%)
            </h3>
            <div style={{ height: 280 }}>
              <Bar
                data={assessmentAvgData}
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
            <h3 style={{ fontSize: 17 }} className="mb-3">
              4. Student Learning Progression Over Time
            </h3>
            <div style={{ height: 280 }}>
              {timelineData.labels.length > 0 ? (
                <Line data={timelineData} options={BASE_CHART_OPTIONS} />
              ) : (
                <div className="flex items-center justify-center h-full text-sm text-muted" style={{ height: '100%' }}>
                  Log task completions or active sessions to plot your timeline.
                </div>
              )}
            </div>
          </div>

          <div className="card">
            <h3 style={{ fontSize: 17 }} className="mb-3">
              5. Pre-Test vs Post-Test Comparison (%)
            </h3>
            <div style={{ height: 280 }}>
              <Bar
                data={prePostData}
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
            <h3 style={{ fontSize: 17 }} className="mb-3">
              6. Framework Difficulty Rating (1–5)
            </h3>
            <div style={{ height: 280 }}>
              <Bar
                data={difficultyData}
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
      )}
    </DashboardLayout>
  );
}
