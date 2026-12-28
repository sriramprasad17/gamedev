import { useEffect, useState, useCallback, useRef } from 'react';
import { Link, useParams } from 'react-router-dom';
import { ArrowLeft, CheckCircle2, XCircle, Send, Clock } from 'lucide-react';
import { DashboardLayout } from '../layouts/DashboardLayout';
import { LoadingState, ErrorState } from '../components/UIStates';
import api, { getApiError } from '../services/api';
import { formatDuration, formatDateTime } from '../utils/format';

export function TakeAssessmentPage() {
  const { slug, type } = useParams();
  const assessmentType = type === 'post' ? 'post' : 'pre';

  const [framework, setFramework] = useState(null);
  const [questions, setQuestions] = useState([]);
  const [previousAttempts, setPreviousAttempts] = useState([]);
  const [answers, setAnswers] = useState({});
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [submitError, setSubmitError] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [elapsedSeconds, setElapsedSeconds] = useState(0);
  const startedAtRef = useRef(Date.now());

  const load = useCallback(async () => {
    setLoading(true);
    setError('');
    setResult(null);
    setAnswers({});
    setElapsedSeconds(0);
    startedAtRef.current = Date.now();
    try {
      const res = await api.get(
        `/assessments/framework/${slug}/questions?type=${assessmentType}`
      );
      setFramework(res.data.framework);
      setQuestions(res.data.questions || []);
      setPreviousAttempts(res.data.previous_attempts || []);
    } catch (err) {
      setError(getApiError(err));
    } finally {
      setLoading(false);
    }
  }, [slug, assessmentType]);

  useEffect(() => {
    load();
  }, [load]);

  useEffect(() => {
    if (loading || result || !questions.length) return;
    const t = setInterval(() => {
      setElapsedSeconds(Math.floor((Date.now() - startedAtRef.current) / 1000));
    }, 1000);
    return () => clearInterval(t);
  }, [loading, result, questions.length]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSubmitError('');
    const unanswered = questions.filter((q) => !answers[q.id]);
    if (unanswered.length > 0) {
      setSubmitError(
        `Please answer all ${questions.length} questions (${unanswered.length} remaining).`
      );
      return;
    }

    setSubmitting(true);
    try {
      const res = await api.post('/assessments/submit', {
        framework_id: framework.id,
        assessment_type: assessmentType,
        answers,
        time_taken_seconds: elapsedSeconds,
      });
      setResult(res.data.attempt);
      setPreviousAttempts((prev) => [res.data.attempt, ...prev]);
    } catch (err) {
      setSubmitError(getApiError(err));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <DashboardLayout
      title={
        framework
          ? `${framework.name} — ${assessmentType === 'pre' ? 'Pre-Test' : 'Post-Test'}`
          : 'Assessment'
      }
      subtitle="Topic-aligned multiple choice evaluation saved as an immutable timestamped attempt."
      actions={
        <div className="flex items-center gap-2">
          {!result && questions.length > 0 && (
            <span className="badge badge-cyan mono">
              <Clock size={12} /> {formatDuration(elapsedSeconds)}
            </span>
          )}
          <Link to="/assessments" className="btn btn-secondary btn-sm">
            <ArrowLeft size={14} /> All Assessments
          </Link>
        </div>
      }
    >
      {loading && <LoadingState message="Preparing assessment questions..." />}
      {!loading && error && <ErrorState message={error} onRetry={load} />}

      {!loading && !error && result && (
        <div className="flex-col gap-5">
          <div
            className="card"
            style={{
              borderColor: 'rgba(255,255,255,0.35)',
              background: 'linear-gradient(135deg, #161616, #0b0b0b)',
            }}
          >
            <div className="flex justify-between items-center flex-wrap gap-4">
              <div>
                <span className="badge badge-emerald mb-2">
                  Attempt #{result.attempt_number} Recorded
                </span>
                <h2 style={{ fontSize: 28 }}>
                  Score: {result.score} / {result.total_questions} ({result.percentage}%)
                </h2>
                <p className="text-sm mt-2">
                  Submitted {formatDateTime(result.submitted_at)} · Time taken:{' '}
                  {formatDuration(result.time_taken_seconds)}
                </p>
              </div>
              <div className="flex gap-2 flex-wrap">
                <Link to={`/frameworks/${slug}`} className="btn btn-primary btn-sm">
                  Back to {framework?.name} Modules
                </Link>
                <button className="btn btn-secondary btn-sm" onClick={load}>
                  Start Another Attempt
                </button>
              </div>
            </div>
          </div>

          <div className="flex-col gap-4">
            {result.answers.map((ans, idx) => (
              <div
                key={ans.id}
                className="card"
                style={{
                  borderLeft: `3px solid ${ans.is_correct ? '#ffffff' : '#52525b'}`,
                }}
              >
                <div className="flex justify-between items-start gap-3 mb-2">
                  <div className="text-sm font-semibold">
                    Q{idx + 1}. {ans.question_text}
                  </div>
                  {ans.is_correct ? (
                    <span className="badge badge-emerald">
                      <CheckCircle2 size={12} /> Correct
                    </span>
                  ) : (
                    <span className="badge badge-rose">
                      <XCircle size={12} /> Incorrect
                    </span>
                  )}
                </div>
                <div className="text-xs text-secondary mt-2">
                  Your answer: <strong>{ans.selected_option}</strong> · Correct answer:{' '}
                  <strong style={{ color: '#ffffff' }}>{ans.correct_option}</strong> · Topic:{' '}
                  <span className="mono">{ans.topic_tag}</span>
                </div>
                {ans.explanation && (
                  <p className="text-xs text-muted mt-2" style={{ marginTop: 8 }}>
                    {ans.explanation}
                  </p>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {!loading && !error && !result && (
        <div className="flex-col gap-5">
          {previousAttempts.length > 0 && (
            <div className="alert alert-info">
              You have {previousAttempts.length} prior attempt
              {previousAttempts.length > 1 ? 's' : ''} (latest:{' '}
              {previousAttempts[0].percentage}%). Submitting creates a new attempt row
              without overwriting previous records.
            </div>
          )}

          {submitError && <div className="alert alert-error">{submitError}</div>}

          <form onSubmit={handleSubmit} className="flex-col gap-4">
            {questions.map((q, idx) => (
              <div key={q.id} className="card">
                <div className="flex justify-between items-center gap-2 mb-3">
                  <span className="badge badge-blue">Question {idx + 1}</span>
                  <div className="flex gap-2">
                    <span className="badge badge-muted mono">{q.topic_tag}</span>
                    <span className="badge badge-muted" style={{ textTransform: 'capitalize' }}>
                      {q.difficulty}
                    </span>
                  </div>
                </div>
                <h3 style={{ fontSize: 17, fontWeight: 600 }} className="mb-4">
                  {q.question_text}
                </h3>

                <div className="grid-2" style={{ gap: 10 }}>
                  {['A', 'B', 'C', 'D'].map((opt) => {
                    const text = q[`option_${opt.toLowerCase()}`];
                    const selected = answers[q.id] === opt;
                    return (
                      <label
                        key={opt}
                        style={{
                          display: 'flex',
                          alignItems: 'flex-start',
                          gap: 10,
                          padding: '12px 14px',
                          borderRadius: 'var(--radius-md)',
                          cursor: 'pointer',
                          background: selected
                            ? 'rgba(255, 255, 255, 0.12)'
                            : 'var(--bg-surface-elevated)',
                          border: `1px solid ${
                            selected ? '#ffffff' : 'var(--border-subtle)'
                          }`,
                          transition: 'all 180ms cubic-bezier(0.22, 1, 0.36, 1)',
                        }}
                      >
                        <input
                          type="radio"
                          name={`q-${q.id}`}
                          value={opt}
                          checked={selected}
                          onChange={() => setAnswers({ ...answers, [q.id]: opt })}
                          style={{ marginTop: 3, accentColor: '#ffffff' }}
                        />
                        <span className="text-sm">
                          <strong className="mono" style={{ marginRight: 6, color: '#ffffff' }}>
                            {opt}.
                          </strong>
                          {text}
                        </span>
                      </label>
                    );
                  })}
                </div>
              </div>
            ))}

            <div className="flex justify-between items-center card">
              <span className="text-sm text-secondary">
                Answered {Object.keys(answers).length} of {questions.length} questions
              </span>
              <button type="submit" className="btn btn-primary" disabled={submitting}>
                <Send size={15} />
                {submitting ? 'Grading & Saving...' : 'Submit Assessment'}
              </button>
            </div>
          </form>
        </div>
      )}
    </DashboardLayout>
  );
}
