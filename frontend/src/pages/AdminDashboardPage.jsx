import { useEffect, useState, useCallback } from 'react';
import { Bar } from 'react-chartjs-2';
import {
  Users,
  Layers,
  BookOpen,
  ClipboardCheck,
  MessageSquare,
  Plus,
  Trash2,
  Edit3,
  X,
} from 'lucide-react';
import '../utils/chartSetup';
import { BASE_CHART_OPTIONS, MONO_SERIES } from '../utils/chartSetup';
import { DashboardLayout } from '../layouts/DashboardLayout';
import { LoadingState, ErrorState } from '../components/UIStates';
import api, { getApiError } from '../services/api';
import { formatDateTime } from '../utils/format';

const TABS = [
  { id: 'overview', label: 'Overview & Analytics' },
  { id: 'users', label: 'Students & Users' },
  { id: 'modules', label: 'Modules' },
  { id: 'tasks', label: 'Tasks' },
  { id: 'questions', label: 'Questions' },
  { id: 'progress', label: 'Student Progress' },
  { id: 'feedback', label: 'Feedback' },
];

export function AdminDashboardPage() {
  const [tab, setTab] = useState('overview');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState({ type: '', text: '' });

  const [overview, setOverview] = useState(null);
  const [users, setUsers] = useState([]);
  const [frameworks, setFrameworks] = useState([]);
  const [modules, setModules] = useState([]);
  const [tasks, setTasks] = useState([]);
  const [questions, setQuestions] = useState([]);
  const [progressRows, setProgressRows] = useState([]);
  const [feedbackRows, setFeedbackRows] = useState([]);

  // Modal editor state for Modules / Tasks / Questions
  const [modal, setModal] = useState(null); // { type: 'module'|'task'|'question', item: obj|null }
  const [formData, setFormData] = useState({});

  const loadAll = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const [ov, us, fws, mods, tks, qs, prg, fbs] = await Promise.all([
        api.get('/admin/overview?data_scope=all'),
        api.get('/admin/users?data_scope=all'),
        api.get('/admin/frameworks'),
        api.get('/admin/modules'),
        api.get('/admin/tasks'),
        api.get('/admin/questions'),
        api.get('/admin/progress?data_scope=all'),
        api.get('/admin/feedback?data_scope=all'),
      ]);
      setOverview(ov.data);
      setUsers(us.data.users || []);
      setFrameworks(fws.data.frameworks || []);
      setModules(mods.data.modules || []);
      setTasks(tks.data.tasks || []);
      setQuestions(qs.data.questions || []);
      setProgressRows(prg.data.progress || []);
      setFeedbackRows(fbs.data.feedback || []);
    } catch (err) {
      setError(getApiError(err));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadAll();
  }, [loadAll]);

  const showNotice = (type, text) => {
    setNotice({ type, text });
    setTimeout(() => setNotice({ type: '', text: '' }), 4000);
  };

  const openModal = (type, item = null) => {
    const defaultFwId = frameworks[0]?.id || 1;
    if (type === 'module') {
      setFormData(
        item
          ? {
              ...item,
              objectives: (item.objectives || []).join('\n'),
            }
          : {
              framework_id: defaultFwId,
              module_number: 6,
              title: '',
              description: '',
              objectives: '',
              expected_outcome: '',
              estimated_minutes: 45,
              difficulty_level: 'beginner',
              is_published: true,
            }
      );
    } else if (type === 'task') {
      setFormData(
        item
          ? { ...item, steps: (item.steps || []).join('\n') }
          : {
              framework_id: defaultFwId,
              module_id: modules.find((m) => m.framework_id === defaultFwId)?.id || 1,
              task_number: 6,
              title: '',
              instructions: '',
              steps: '',
              expected_outcome: '',
              estimated_minutes: 30,
              submission_prompt: '',
            }
      );
    } else if (type === 'question') {
      setFormData(
        item
          ? { ...item }
          : {
              framework_id: defaultFwId,
              assessment_type: 'pre',
              question_text: '',
              option_a: '',
              option_b: '',
              option_c: '',
              option_d: '',
              correct_option: 'A',
              explanation: '',
              topic_tag: 'fundamentals',
              difficulty: 'easy',
              question_order: 6,
              is_active: true,
            }
      );
    }
    setModal({ type, item });
  };

  const handleSaveModal = async (e) => {
    e.preventDefault();
    try {
      const { type, item } = modal;
      if (type === 'module') {
        if (item) await api.put(`/admin/modules/${item.id}`, formData);
        else await api.post('/admin/modules', formData);
      } else if (type === 'task') {
        if (item) await api.put(`/admin/tasks/${item.id}`, formData);
        else await api.post('/admin/tasks', formData);
      } else if (type === 'question') {
        if (item) await api.put(`/admin/questions/${item.id}`, formData);
        else await api.post('/admin/questions', formData);
      }
      setModal(null);
      showNotice('success', `${type.charAt(0).toUpperCase() + type.slice(1)} saved successfully.`);
      loadAll();
    } catch (err) {
      showNotice('error', getApiError(err));
    }
  };

  const handleDelete = async (endpoint, label) => {
    if (!window.confirm(`Delete this ${label}? This cannot be undone.`)) return;
    try {
      await api.delete(endpoint);
      showNotice('success', `${label} deleted.`);
      loadAll();
    } catch (err) {
      showNotice('error', getApiError(err));
    }
  };

  const handleToggleUser = async (user) => {
    try {
      await api.patch(`/admin/users/${user.id}/status`, { is_active: !user.is_active });
      showNotice('success', `Updated status for ${user.full_name}.`);
      loadAll();
    } catch (err) {
      showNotice('error', getApiError(err));
    }
  };

  const stats = overview?.stats;
  const cmpItems = overview?.comparison?.frameworks || [];

  return (
    <DashboardLayout
      title="Administrator Console"
      subtitle="Manage frameworks, curriculum modules, tasks, assessments, student accounts, and research analytics."
    >
      {loading && <LoadingState message="Loading administrator console..." />}
      {!loading && error && <ErrorState message={error} onRetry={loadAll} />}

      {!loading && !error && (
        <>
          {notice.text && (
            <div
              className={`alert ${
                notice.type === 'success' ? 'alert-success' : 'alert-error'
              } mb-4`}
            >
              {notice.text}
            </div>
          )}

          <div className="tabs">
            {TABS.map((t) => (
              <button
                key={t.id}
                className={`tab-btn ${tab === t.id ? 'active' : ''}`}
                onClick={() => setTab(t.id)}
              >
                {t.label}
              </button>
            ))}
          </div>

          {tab === 'overview' && stats && (
            <div className="flex-col gap-5">
              <div className="grid-4">
                <div className="card stat-card animate-enter stagger-1">
                  <div className="stat-icon"><Users size={18} /></div>
                  <div className="stat-value">{stats.total_users}</div>
                  <div className="stat-label">
                    Total Users ({stats.real_students} real · {stats.demo_students} demo)
                  </div>
                </div>
                <div className="card stat-card animate-enter stagger-2">
                  <div className="stat-icon"><Layers size={18} /></div>
                  <div className="stat-value">{stats.total_modules}</div>
                  <div className="stat-label">
                    Modules across {stats.total_frameworks} frameworks
                  </div>
                </div>
                <div className="card stat-card animate-enter stagger-3">
                  <div className="stat-icon"><ClipboardCheck size={18} /></div>
                  <div className="stat-value">{stats.total_attempts}</div>
                  <div className="stat-label">
                    Assessment Attempts ({stats.total_questions} Qs)
                  </div>
                </div>
                <div className="card stat-card animate-enter stagger-4">
                  <div className="stat-icon"><MessageSquare size={18} /></div>
                  <div className="stat-value">{stats.total_feedback}</div>
                  <div className="stat-label">Feedback Submissions</div>
                </div>
              </div>

              <div className="card">
                <h3 style={{ fontSize: 18 }} className="mb-3">
                  Platform-Wide Completion % (All Records Including Demo)
                </h3>
                <div style={{ height: 290 }}>
                  <Bar
                    data={{
                      labels: cmpItems.map((c) => c.name),
                      datasets: [
                        {
                          label: 'Avg Completion %',
                          data: cmpItems.map((c) => c.avg_completion_percentage ?? 0),
                          backgroundColor: cmpItems.map((_, idx) => MONO_SERIES[idx % MONO_SERIES.length]),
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
            </div>
          )}

          {tab === 'users' && (
            <div className="card">
              <h3 style={{ fontSize: 18 }} className="mb-4">Registered Users ({users.length})</h3>
              <div className="table-wrap">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Name</th>
                      <th>Email</th>
                      <th>Role</th>
                      <th>Type</th>
                      <th>Tasks Done</th>
                      <th>Hours</th>
                      <th>Status</th>
                      <th>Action</th>
                    </tr>
                  </thead>
                  <tbody>
                    {users.map((u) => (
                      <tr key={u.id}>
                        <td className="font-semibold">{u.full_name}</td>
                        <td className="text-secondary">{u.email}</td>
                        <td>
                          <span className={`badge ${u.role === 'admin' ? 'badge-purple' : 'badge-blue'}`}>
                            {u.role}
                          </span>
                        </td>
                        <td>
                          <span className={`badge ${u.is_demo ? 'badge-amber' : 'badge-emerald'}`}>
                            {u.is_demo ? 'Demo' : 'Real'}
                          </span>
                        </td>
                        <td className="mono">{u.completed_tasks}</td>
                        <td className="mono">{u.total_learning_hours}h</td>
                        <td>
                          <span className={`badge ${u.is_active ? 'badge-emerald' : 'badge-rose'}`}>
                            {u.is_active ? 'Active' : 'Disabled'}
                          </span>
                        </td>
                        <td>
                          {u.role !== 'admin' && (
                            <button
                              className="btn btn-secondary btn-sm"
                              onClick={() => handleToggleUser(u)}
                            >
                              {u.is_active ? 'Disable' : 'Enable'}
                            </button>
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {tab === 'modules' && (
            <div className="card">
              <div className="flex justify-between items-center mb-4 flex-wrap gap-2">
                <h3 style={{ fontSize: 18 }}>
                  <BookOpen size={17} style={{ verticalAlign: 'middle', marginRight: 6 }} />
                  Learning Modules ({modules.length})
                </h3>
                <button className="btn btn-primary btn-sm" onClick={() => openModal('module')}>
                  <Plus size={14} /> Add Module
                </button>
              </div>
              <div className="table-wrap">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Framework</th>
                      <th>#</th>
                      <th>Title</th>
                      <th>Level</th>
                      <th>Est. Min</th>
                      <th>Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {modules.map((m) => (
                      <tr key={m.id}>
                        <td>{m.framework_name}</td>
                        <td className="mono">{m.module_number}</td>
                        <td className="font-semibold">{m.title}</td>
                        <td style={{ textTransform: 'capitalize' }}>{m.difficulty_level}</td>
                        <td className="mono">{m.estimated_minutes}m</td>
                        <td>
                          <div className="flex gap-2">
                            <button className="btn btn-secondary btn-sm" onClick={() => openModal('module', m)}>
                              <Edit3 size={13} />
                            </button>
                            <button className="btn btn-danger btn-sm" onClick={() => handleDelete(`/admin/modules/${m.id}`, 'module')}>
                              <Trash2 size={13} />
                            </button>
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {tab === 'tasks' && (
            <div className="card">
              <div className="flex justify-between items-center mb-4 flex-wrap gap-2">
                <h3 style={{ fontSize: 18 }}>Practical Tasks ({tasks.length})</h3>
                <button className="btn btn-primary btn-sm" onClick={() => openModal('task')}>
                  <Plus size={14} /> Add Task
                </button>
              </div>
              <div className="table-wrap">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Framework</th>
                      <th>#</th>
                      <th>Title</th>
                      <th>Est. Min</th>
                      <th>Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {tasks.map((t) => (
                      <tr key={t.id}>
                        <td>{t.framework_name}</td>
                        <td className="mono">{t.task_number}</td>
                        <td className="font-semibold">{t.title}</td>
                        <td className="mono">{t.estimated_minutes}m</td>
                        <td>
                          <div className="flex gap-2">
                            <button className="btn btn-secondary btn-sm" onClick={() => openModal('task', t)}>
                              <Edit3 size={13} />
                            </button>
                            <button className="btn btn-danger btn-sm" onClick={() => handleDelete(`/admin/tasks/${t.id}`, 'task')}>
                              <Trash2 size={13} />
                            </button>
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {tab === 'questions' && (
            <div className="card">
              <div className="flex justify-between items-center mb-4 flex-wrap gap-2">
                <h3 style={{ fontSize: 18 }}>Assessment Questions ({questions.length})</h3>
                <button className="btn btn-primary btn-sm" onClick={() => openModal('question')}>
                  <Plus size={14} /> Add Question
                </button>
              </div>
              <div className="table-wrap">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Framework</th>
                      <th>Type</th>
                      <th>Topic</th>
                      <th>Question</th>
                      <th>Ans</th>
                      <th>Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {questions.map((q) => (
                      <tr key={q.id}>
                        <td>{q.framework_name}</td>
                        <td>
                          <span className={`badge ${q.assessment_type === 'pre' ? 'badge-blue' : 'badge-emerald'}`}>
                            {q.assessment_type}
                          </span>
                        </td>
                        <td className="mono text-xs">{q.topic_tag}</td>
                        <td style={{ maxWidth: 320 }}>{q.question_text}</td>
                        <td className="mono font-semibold">{q.correct_option}</td>
                        <td>
                          <div className="flex gap-2">
                            <button className="btn btn-secondary btn-sm" onClick={() => openModal('question', q)}>
                              <Edit3 size={13} />
                            </button>
                            <button className="btn btn-danger btn-sm" onClick={() => handleDelete(`/admin/questions/${q.id}`, 'question')}>
                              <Trash2 size={13} />
                            </button>
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {tab === 'progress' && (
            <div className="card">
              <h3 style={{ fontSize: 18 }} className="mb-4">Recent Student Progress Rows</h3>
              <div className="table-wrap">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Student</th>
                      <th>Framework</th>
                      <th>Task</th>
                      <th>Status</th>
                      <th>Time (min)</th>
                      <th>Diff</th>
                      <th>Dataset</th>
                    </tr>
                  </thead>
                  <tbody>
                    {progressRows.map((p) => (
                      <tr key={p.id}>
                        <td>{p.student_name || `User #${p.user_id}`}</td>
                        <td>{p.framework_name}</td>
                        <td>{p.task_title}</td>
                        <td>
                          <span className={`badge ${p.status === 'completed' ? 'badge-emerald' : 'badge-cyan'}`}>
                            {p.status}
                          </span>
                        </td>
                        <td className="mono">{p.time_spent_minutes}</td>
                        <td className="mono">{p.difficulty_rating ?? '—'}</td>
                        <td>
                          <span className={`badge ${p.is_demo ? 'badge-amber' : 'badge-emerald'}`}>
                            {p.is_demo ? 'Demo' : 'Real'}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {tab === 'feedback' && (
            <div className="card">
              <h3 style={{ fontSize: 18 }} className="mb-4">Submitted Feedback ({feedbackRows.length})</h3>
              <div className="table-wrap">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Student</th>
                      <th>Framework</th>
                      <th>Exp / Diff</th>
                      <th>Experience</th>
                      <th>Date</th>
                      <th>Dataset</th>
                    </tr>
                  </thead>
                  <tbody>
                    {feedbackRows.map((f) => (
                      <tr key={f.id}>
                        <td>{f.student_name || '—'}</td>
                        <td>{f.framework_name}</td>
                        <td className="mono">{f.overall_rating}/5 · {f.difficulty_rating}/5</td>
                        <td style={{ maxWidth: 340 }}>{f.learning_experience}</td>
                        <td className="text-xs text-muted">{formatDateTime(f.created_at)}</td>
                        <td>
                          <span className={`badge ${f.is_demo ? 'badge-amber' : 'badge-emerald'}`}>
                            {f.is_demo ? 'Demo' : 'Real'}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </>
      )}

      {/* Editor Modal */}
      {modal && (
        <div className="modal-overlay" onClick={() => setModal(null)}>
          <div className="modal-card" onClick={(e) => e.stopPropagation()}>
            <div className="flex justify-between items-center mb-4">
              <h2 style={{ fontSize: 20, textTransform: 'capitalize' }}>
                {modal.item ? `Edit ${modal.type}` : `Create New ${modal.type}`}
              </h2>
              <button className="btn btn-ghost btn-sm" onClick={() => setModal(null)}>
                <X size={18} />
              </button>
            </div>

            <form onSubmit={handleSaveModal} className="flex-col gap-3">
              {modal.type === 'module' && (
                <>
                  {!modal.item && (
                    <div className="grid-2">
                      <div className="form-group">
                        <label className="form-label">Framework</label>
                        <select
                          className="select"
                          value={formData.framework_id}
                          onChange={(e) => setFormData({ ...formData, framework_id: Number(e.target.value) })}
                        >
                          {frameworks.map((f) => (
                            <option key={f.id} value={f.id}>{f.name}</option>
                          ))}
                        </select>
                      </div>
                      <div className="form-group">
                        <label className="form-label">Module #</label>
                        <input
                          type="number"
                          className="input"
                          value={formData.module_number}
                          onChange={(e) => setFormData({ ...formData, module_number: Number(e.target.value) })}
                        />
                      </div>
                    </div>
                  )}
                  <div className="form-group">
                    <label className="form-label">Title</label>
                    <input className="input" required value={formData.title} onChange={(e) => setFormData({ ...formData, title: e.target.value })} />
                  </div>
                  <div className="form-group">
                    <label className="form-label">Description</label>
                    <textarea className="textarea" required value={formData.description} onChange={(e) => setFormData({ ...formData, description: e.target.value })} />
                  </div>
                  <div className="form-group">
                    <label className="form-label">Objectives (one per line)</label>
                    <textarea className="textarea" value={formData.objectives} onChange={(e) => setFormData({ ...formData, objectives: e.target.value })} />
                  </div>
                  <div className="form-group">
                    <label className="form-label">Expected Outcome</label>
                    <input className="input" required value={formData.expected_outcome} onChange={(e) => setFormData({ ...formData, expected_outcome: e.target.value })} />
                  </div>
                  <div className="grid-2">
                    <div className="form-group">
                      <label className="form-label">Estimated Minutes</label>
                      <input type="number" className="input" value={formData.estimated_minutes} onChange={(e) => setFormData({ ...formData, estimated_minutes: Number(e.target.value) })} />
                    </div>
                    <div className="form-group">
                      <label className="form-label">Difficulty</label>
                      <select className="select" value={formData.difficulty_level} onChange={(e) => setFormData({ ...formData, difficulty_level: e.target.value })}>
                        <option value="beginner">Beginner</option>
                        <option value="easy">Easy</option>
                        <option value="intermediate">Intermediate</option>
                      </select>
                    </div>
                  </div>
                </>
              )}

              {modal.type === 'task' && (
                <>
                  {!modal.item && (
                    <div className="grid-3">
                      <div className="form-group">
                        <label className="form-label">Framework</label>
                        <select className="select" value={formData.framework_id} onChange={(e) => setFormData({ ...formData, framework_id: Number(e.target.value) })}>
                          {frameworks.map((f) => <option key={f.id} value={f.id}>{f.name}</option>)}
                        </select>
                      </div>
                      <div className="form-group">
                        <label className="form-label">Module ID</label>
                        <select className="select" value={formData.module_id} onChange={(e) => setFormData({ ...formData, module_id: Number(e.target.value) })}>
                          {modules.map((m) => <option key={m.id} value={m.id}>{m.framework_name} M{m.module_number}</option>)}
                        </select>
                      </div>
                      <div className="form-group">
                        <label className="form-label">Task #</label>
                        <input type="number" className="input" value={formData.task_number} onChange={(e) => setFormData({ ...formData, task_number: Number(e.target.value) })} />
                      </div>
                    </div>
                  )}
                  <div className="form-group">
                    <label className="form-label">Title</label>
                    <input className="input" required value={formData.title} onChange={(e) => setFormData({ ...formData, title: e.target.value })} />
                  </div>
                  <div className="form-group">
                    <label className="form-label">Instructions</label>
                    <textarea className="textarea" required value={formData.instructions} onChange={(e) => setFormData({ ...formData, instructions: e.target.value })} />
                  </div>
                  <div className="form-group">
                    <label className="form-label">Steps (one per line)</label>
                    <textarea className="textarea" value={formData.steps} onChange={(e) => setFormData({ ...formData, steps: e.target.value })} />
                  </div>
                  <div className="form-group">
                    <label className="form-label">Expected Outcome</label>
                    <input className="input" required value={formData.expected_outcome} onChange={(e) => setFormData({ ...formData, expected_outcome: e.target.value })} />
                  </div>
                </>
              )}

              {modal.type === 'question' && (
                <>
                  <div className="grid-3">
                    <div className="form-group">
                      <label className="form-label">Framework</label>
                      <select className="select" value={formData.framework_id} onChange={(e) => setFormData({ ...formData, framework_id: Number(e.target.value) })}>
                        {frameworks.map((f) => <option key={f.id} value={f.id}>{f.name}</option>)}
                      </select>
                    </div>
                    <div className="form-group">
                      <label className="form-label">Type</label>
                      <select className="select" value={formData.assessment_type} onChange={(e) => setFormData({ ...formData, assessment_type: e.target.value })}>
                        <option value="pre">Pre-Test</option>
                        <option value="post">Post-Test</option>
                      </select>
                    </div>
                    <div className="form-group">
                      <label className="form-label">Correct Option</label>
                      <select className="select" value={formData.correct_option} onChange={(e) => setFormData({ ...formData, correct_option: e.target.value })}>
                        {['A', 'B', 'C', 'D'].map((o) => <option key={o} value={o}>{o}</option>)}
                      </select>
                    </div>
                  </div>
                  <div className="form-group">
                    <label className="form-label">Question Text</label>
                    <textarea className="textarea" required value={formData.question_text} onChange={(e) => setFormData({ ...formData, question_text: e.target.value })} />
                  </div>
                  <div className="grid-2">
                    {['a', 'b', 'c', 'd'].map((o) => (
                      <div key={o} className="form-group">
                        <label className="form-label">Option {o.toUpperCase()}</label>
                        <input
                          className="input"
                          required
                          value={formData[`option_${o}`] || ''}
                          onChange={(e) => setFormData({ ...formData, [`option_${o}`]: e.target.value })}
                        />
                      </div>
                    ))}
                  </div>
                  <div className="grid-2">
                    <div className="form-group">
                      <label className="form-label">Topic Tag</label>
                      <input className="input" value={formData.topic_tag} onChange={(e) => setFormData({ ...formData, topic_tag: e.target.value })} />
                    </div>
                    <div className="form-group">
                      <label className="form-label">Explanation</label>
                      <input className="input" value={formData.explanation || ''} onChange={(e) => setFormData({ ...formData, explanation: e.target.value })} />
                    </div>
                  </div>
                </>
              )}

              <div className="flex justify-end gap-2 mt-4" style={{ justifyContent: 'flex-end' }}>
                <button type="button" className="btn btn-secondary" onClick={() => setModal(null)}>
                  Cancel
                </button>
                <button type="submit" className="btn btn-primary">
                  Save Changes
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </DashboardLayout>
  );
}
