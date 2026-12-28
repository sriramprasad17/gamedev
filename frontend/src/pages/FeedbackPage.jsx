import { useEffect, useState, useCallback } from 'react';
import { MessageSquarePlus, Send, Trash2 } from 'lucide-react';
import { DashboardLayout } from '../layouts/DashboardLayout';
import { LoadingState, ErrorState, EmptyState } from '../components/UIStates';
import api, { getApiError } from '../services/api';
import { formatDate } from '../utils/format';

export function FeedbackPage() {
  const [frameworks, setFrameworks] = useState([]);
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [statusMsg, setStatusMsg] = useState({ type: '', text: '' });
  const [submitting, setSubmitting] = useState(false);

  const [form, setForm] = useState({
    framework_slug: 'unity',
    overall_rating: 4,
    difficulty_rating: 3,
    learning_experience: '',
    challenges_faced: '',
    suggestions: '',
  });

  const load = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const [fwRes, fbRes] = await Promise.all([
        api.get('/frameworks'),
        api.get('/feedback/mine'),
      ]);
      const fws = fwRes.data.frameworks || [];
      setFrameworks(fws);
      setItems(fbRes.data.feedback || []);
      if (fws.length > 0 && !form.framework_slug) {
        setForm((prev) => ({ ...prev, framework_slug: fws[0].slug }));
      }
    } catch (err) {
      setError(getApiError(err));
    } finally {
      setLoading(false);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setStatusMsg({ type: '', text: '' });
    if (form.learning_experience.trim().length < 10) {
      setStatusMsg({
        type: 'error',
        text: 'Please write at least 10 characters describing your learning experience.',
      });
      return;
    }
    setSubmitting(true);
    try {
      const res = await api.post('/feedback', {
        ...form,
        overall_rating: Number(form.overall_rating),
        difficulty_rating: Number(form.difficulty_rating),
      });
      setItems((prev) => [res.data.feedback, ...prev]);
      setForm((prev) => ({
        ...prev,
        overall_rating: 4,
        difficulty_rating: 3,
        learning_experience: '',
        challenges_faced: '',
        suggestions: '',
      }));
      setStatusMsg({ type: 'success', text: res.data.message });
    } catch (err) {
      setStatusMsg({ type: 'error', text: getApiError(err) });
    } finally {
      setSubmitting(false);
    }
  };

  const handleDelete = async (id) => {
    try {
      await api.delete(`/feedback/${id}`);
      setItems((prev) => prev.filter((item) => item.id !== id));
    } catch (err) {
      setStatusMsg({ type: 'error', text: getApiError(err) });
    }
  };

  return (
    <DashboardLayout
      title="Student Learning Feedback"
      subtitle="Share honest observations on each framework to enrich the capstone research dataset."
    >
      {loading && <LoadingState message="Loading feedback form..." />}
      {!loading && error && <ErrorState message={error} onRetry={load} />}

      {!loading && !error && (
        <div className="grid-2" style={{ alignItems: 'start' }}>
          <div className="card">
            <div className="flex items-center gap-2 mb-4">
              <MessageSquarePlus size={19} color="#ffffff" />
              <h2 style={{ fontSize: 19 }}>Submit Framework Feedback</h2>
            </div>

            {statusMsg.text && (
              <div
                className={`alert ${
                  statusMsg.type === 'success' ? 'alert-success' : 'alert-error'
                } mb-4`}
              >
                {statusMsg.text}
              </div>
            )}

            <form onSubmit={handleSubmit} className="flex-col gap-4">
              <div className="form-group">
                <label className="form-label" htmlFor="fb-fw">Framework</label>
                <select
                  id="fb-fw"
                  className="select"
                  value={form.framework_slug}
                  onChange={(e) =>
                    setForm({ ...form, framework_slug: e.target.value })
                  }
                >
                  {frameworks.map((fw) => (
                    <option key={fw.id} value={fw.slug}>
                      {fw.name} ({fw.primary_language})
                    </option>
                  ))}
                </select>
              </div>

              <div className="grid-2">
                <div className="form-group">
                  <label className="form-label">Overall Experience (1–5)</label>
                  <div className="flex gap-1">
                    {[1, 2, 3, 4, 5].map((n) => (
                      <button
                        key={n}
                        type="button"
                        onClick={() => setForm({ ...form, overall_rating: n })}
                        className={`btn btn-sm ${
                          Number(form.overall_rating) === n
                            ? 'btn-primary'
                            : 'btn-secondary'
                        }`}
                        style={{ flex: 1, padding: '6px 0' }}
                      >
                        {n}
                      </button>
                    ))}
                  </div>
                </div>

                <div className="form-group">
                  <label className="form-label">Difficulty Rating (1–5)</label>
                  <div className="flex gap-1">
                    {[1, 2, 3, 4, 5].map((n) => (
                      <button
                        key={n}
                        type="button"
                        onClick={() => setForm({ ...form, difficulty_rating: n })}
                        className={`btn btn-sm ${
                          Number(form.difficulty_rating) === n
                            ? 'btn-primary'
                            : 'btn-secondary'
                        }`}
                        style={{ flex: 1, padding: '6px 0' }}
                      >
                        {n}
                      </button>
                    ))}
                  </div>
                </div>
              </div>

              <div className="form-group">
                <label className="form-label" htmlFor="fb-exp">
                  Learning Experience *
                </label>
                <textarea
                  id="fb-exp"
                  className="textarea"
                  placeholder="How easy or challenging was it to build your first 2D/3D prototype?"
                  value={form.learning_experience}
                  onChange={(e) =>
                    setForm({ ...form, learning_experience: e.target.value })
                  }
                />
              </div>

              <div className="form-group">
                <label className="form-label" htmlFor="fb-chal">Challenges Faced</label>
                <textarea
                  id="fb-chal"
                  className="textarea"
                  style={{ minHeight: 72 }}
                  placeholder="Installation hurdles, scripting concepts, editor confusion..."
                  value={form.challenges_faced}
                  onChange={(e) =>
                    setForm({ ...form, challenges_faced: e.target.value })
                  }
                />
              </div>

              <div className="form-group">
                <label className="form-label" htmlFor="fb-sug">
                  Suggestions for Beginners
                </label>
                <textarea
                  id="fb-sug"
                  className="textarea"
                  style={{ minHeight: 72 }}
                  placeholder="What resource or tip would help the next cohort?"
                  value={form.suggestions}
                  onChange={(e) => setForm({ ...form, suggestions: e.target.value })}
                />
              </div>

              <button type="submit" className="btn btn-primary" disabled={submitting}>
                <Send size={15} /> {submitting ? 'Submitting...' : 'Submit Feedback'}
              </button>
            </form>
          </div>

          <div className="card">
            <h2 style={{ fontSize: 19 }} className="mb-4">
              My Submitted Feedback ({items.length})
            </h2>
            {items.length === 0 ? (
              <EmptyState
                icon={MessageSquarePlus}
                title="No feedback submitted yet"
                description="Share your experience after testing any framework to see your submissions here."
              />
            ) : (
              <div className="flex-col gap-3">
                {items.map((item) => (
                  <div
                    key={item.id}
                    style={{
                      padding: 14,
                      borderRadius: 'var(--radius-md)',
                      background: 'var(--bg-surface-elevated)',
                      border: '1px solid var(--border-subtle)',
                    }}
                  >
                    <div className="flex justify-between items-start gap-2 mb-2">
                      <div className="flex items-center gap-2 flex-wrap">
                        <strong className="text-sm">{item.framework_name}</strong>
                        <span className="badge badge-blue">
                          Exp {item.overall_rating}/5
                        </span>
                        <span className="badge badge-amber">
                          Diff {item.difficulty_rating}/5
                        </span>
                      </div>
                      <button
                        className="btn btn-ghost btn-sm"
                        style={{ padding: 4 }}
                        onClick={() => handleDelete(item.id)}
                        aria-label="Delete feedback"
                      >
                        <Trash2 size={14} color="#a1a1aa" />
                      </button>
                    </div>
                    <p className="text-sm" style={{ color: '#fafafa' }}>
                      {item.learning_experience}
                    </p>
                    {item.challenges_faced && (
                      <p className="text-xs text-muted mt-2" style={{ marginTop: 6 }}>
                        <strong>Challenges:</strong> {item.challenges_faced}
                      </p>
                    )}
                    {item.suggestions && (
                      <p className="text-xs text-muted mt-1" style={{ marginTop: 4 }}>
                        <strong>Suggestions:</strong> {item.suggestions}
                      </p>
                    )}
                    <div className="text-xs text-muted mt-2" style={{ marginTop: 8 }}>
                      Submitted {formatDate(item.created_at)}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      )}
    </DashboardLayout>
  );
}
