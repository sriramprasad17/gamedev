import { useEffect, useState } from 'react';
import { Save, KeyRound } from 'lucide-react';
import { DashboardLayout } from '../layouts/DashboardLayout';
import api, { getApiError } from '../services/api';
import { useAuth } from '../context/AuthContext';
import { formatDate, EXPERIENCE_LABELS } from '../utils/format';

export function ProfilePage() {
  const { user, updateUserLocal } = useAuth();
  const [profile, setProfile] = useState({
    full_name: user?.full_name || '',
    institution: user?.institution || '',
    experience_level: user?.experience_level || 'complete_beginner',
    bio: user?.bio || '',
  });
  const [pwForm, setPwForm] = useState({
    current_password: '',
    new_password: '',
    confirm_password: '',
  });
  const [profileMsg, setProfileMsg] = useState({ type: '', text: '' });
  const [pwMsg, setPwMsg] = useState({ type: '', text: '' });
  const [savingProfile, setSavingProfile] = useState(false);
  const [savingPw, setSavingPw] = useState(false);

  useEffect(() => {
    api
      .get('/users/profile')
      .then((res) => {
        const u = res.data.user;
        updateUserLocal(u);
        setProfile({
          full_name: u.full_name || '',
          institution: u.institution || '',
          experience_level: u.experience_level || 'complete_beginner',
          bio: u.bio || '',
        });
      })
      .catch(() => {});
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handleProfileSave = async (e) => {
    e.preventDefault();
    setProfileMsg({ type: '', text: '' });
    if (profile.full_name.trim().length < 2) {
      setProfileMsg({ type: 'error', text: 'Full name must be at least 2 characters.' });
      return;
    }
    setSavingProfile(true);
    try {
      const res = await api.put('/users/profile', profile);
      updateUserLocal(res.data.user);
      setProfileMsg({ type: 'success', text: 'Profile updated successfully.' });
    } catch (err) {
      setProfileMsg({ type: 'error', text: getApiError(err) });
    } finally {
      setSavingProfile(false);
    }
  };

  const handlePasswordChange = async (e) => {
    e.preventDefault();
    setPwMsg({ type: '', text: '' });
    if (!pwForm.current_password || !pwForm.new_password) {
      setPwMsg({ type: 'error', text: 'Fill in both current and new passwords.' });
      return;
    }
    if (pwForm.new_password !== pwForm.confirm_password) {
      setPwMsg({ type: 'error', text: 'New passwords do not match.' });
      return;
    }
    setSavingPw(true);
    try {
      await api.put('/users/change-password', {
        current_password: pwForm.current_password,
        new_password: pwForm.new_password,
      });
      setPwForm({ current_password: '', new_password: '', confirm_password: '' });
      setPwMsg({ type: 'success', text: 'Password changed securely.' });
    } catch (err) {
      setPwMsg({ type: 'error', text: getApiError(err) });
    } finally {
      setSavingPw(false);
    }
  };

  return (
    <DashboardLayout
      title="My Profile"
      subtitle="Manage your learner information, experience baseline, and account security."
    >
      <div className="grid-2" style={{ alignItems: 'start' }}>
        <div className="card">
          <div className="flex items-center gap-4 mb-6">
            <div
              style={{
                width: 56,
                height: 56,
                borderRadius: 16,
                background: '#ffffff',
                color: '#050505',
                display: 'grid',
                placeItems: 'center',
                fontSize: 22,
                fontWeight: 700,
              }}
            >
              {(user?.full_name || 'U').slice(0, 1).toUpperCase()}
            </div>
            <div>
              <h2 style={{ fontSize: 20 }}>{user?.full_name}</h2>
              <p className="text-sm">{user?.email}</p>
              <div className="flex gap-2 mt-2">
                <span className="badge badge-blue" style={{ textTransform: 'capitalize' }}>
                  {user?.role}
                </span>
                <span className="badge badge-muted">
                  Joined {formatDate(user?.created_at)}
                </span>
              </div>
            </div>
          </div>

          {profileMsg.text && (
            <div
              className={`alert ${
                profileMsg.type === 'success' ? 'alert-success' : 'alert-error'
              } mb-4`}
            >
              {profileMsg.text}
            </div>
          )}

          <form onSubmit={handleProfileSave} className="flex-col gap-4">
            <div className="form-group">
              <label className="form-label" htmlFor="prof-name">Full Name</label>
              <input
                id="prof-name"
                className="input"
                value={profile.full_name}
                onChange={(e) => setProfile({ ...profile, full_name: e.target.value })}
              />
            </div>

            <div className="form-group">
              <label className="form-label" htmlFor="prof-inst">Institution</label>
              <input
                id="prof-inst"
                className="input"
                value={profile.institution}
                onChange={(e) => setProfile({ ...profile, institution: e.target.value })}
              />
            </div>

            <div className="form-group">
              <label className="form-label" htmlFor="prof-exp">Experience Level</label>
              <select
                id="prof-exp"
                className="select"
                value={profile.experience_level}
                onChange={(e) =>
                  setProfile({ ...profile, experience_level: e.target.value })
                }
              >
                {Object.entries(EXPERIENCE_LABELS).map(([k, v]) => (
                  <option key={k} value={k}>
                    {v}
                  </option>
                ))}
              </select>
            </div>

            <div className="form-group">
              <label className="form-label" htmlFor="prof-bio">Learning Goals / Bio</label>
              <textarea
                id="prof-bio"
                className="textarea"
                placeholder="Tell us what kinds of games you want to build..."
                value={profile.bio}
                onChange={(e) => setProfile({ ...profile, bio: e.target.value })}
              />
            </div>

            <button className="btn btn-primary" type="submit" disabled={savingProfile}>
              <Save size={15} /> {savingProfile ? 'Saving...' : 'Save Changes'}
            </button>
          </form>
        </div>

        <div className="flex-col gap-5">
          <div className="card">
            <h3 style={{ fontSize: 18 }} className="mb-4">Account Summary</h3>
            <div className="grid-2">
              <div
                style={{
                  padding: 14,
                  background: 'var(--bg-surface-elevated)',
                  borderRadius: 'var(--radius-md)',
                }}
              >
                <div className="text-xs text-muted">Completed Tasks</div>
                <div className="stat-value" style={{ fontSize: 22, marginTop: 4 }}>
                  {user?.completed_tasks ?? 0}
                </div>
              </div>
              <div
                style={{
                  padding: 14,
                  background: 'var(--bg-surface-elevated)',
                  borderRadius: 'var(--radius-md)',
                }}
              >
                <div className="text-xs text-muted">Active Learning Time</div>
                <div className="stat-value" style={{ fontSize: 22, marginTop: 4 }}>
                  {user?.total_learning_hours ?? 0}h
                </div>
              </div>
            </div>
          </div>

          <div className="card">
            <div className="flex items-center gap-2 mb-4">
              <KeyRound size={18} color="#ffffff" />
              <h3 style={{ fontSize: 18 }}>Change Password</h3>
            </div>

            {pwMsg.text && (
              <div
                className={`alert ${
                  pwMsg.type === 'success' ? 'alert-success' : 'alert-error'
                } mb-4`}
              >
                {pwMsg.text}
              </div>
            )}

            <form onSubmit={handlePasswordChange} className="flex-col gap-4">
              <div className="form-group">
                <label className="form-label" htmlFor="cur-pw">Current Password</label>
                <input
                  id="cur-pw"
                  type="password"
                  className="input"
                  value={pwForm.current_password}
                  onChange={(e) =>
                    setPwForm({ ...pwForm, current_password: e.target.value })
                  }
                />
              </div>
              <div className="form-group">
                <label className="form-label" htmlFor="new-pw">New Password</label>
                <input
                  id="new-pw"
                  type="password"
                  className="input"
                  placeholder="Min 8 chars, include letter & number"
                  value={pwForm.new_password}
                  onChange={(e) => setPwForm({ ...pwForm, new_password: e.target.value })}
                />
              </div>
              <div className="form-group">
                <label className="form-label" htmlFor="conf-pw">Confirm New Password</label>
                <input
                  id="conf-pw"
                  type="password"
                  className="input"
                  value={pwForm.confirm_password}
                  onChange={(e) =>
                    setPwForm({ ...pwForm, confirm_password: e.target.value })
                  }
                />
              </div>
              <button className="btn btn-secondary" type="submit" disabled={savingPw}>
                {savingPw ? 'Updating...' : 'Update Password'}
              </button>
            </form>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
