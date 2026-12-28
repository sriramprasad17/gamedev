import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { UserPlus, ArrowRight } from 'lucide-react';
import { PublicLayout } from '../layouts/PublicLayout';
import { useAuth } from '../context/AuthContext';
import { getApiError } from '../services/api';

export function RegisterPage() {
  const { register } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({
    full_name: '',
    email: '',
    password: '',
    confirm_password: '',
    institution: '',
    experience_level: 'complete_beginner',
  });
  const [errors, setErrors] = useState({});
  const [serverError, setServerError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const validate = () => {
    const next = {};
    if (form.full_name.trim().length < 2) next.full_name = 'Enter your full name.';
    if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(form.email.trim())) {
      next.email = 'Enter a valid email address.';
    }
    if (form.password.length < 8) {
      next.password = 'Password must be at least 8 characters.';
    } else if (!/[A-Za-z]/.test(form.password) || !/\d/.test(form.password)) {
      next.password = 'Include at least one letter and one number.';
    }
    if (form.password !== form.confirm_password) {
      next.confirm_password = 'Passwords do not match.';
    }
    setErrors(next);
    return Object.keys(next).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setServerError('');
    if (!validate()) return;
    setSubmitting(true);
    try {
      await register({
        full_name: form.full_name.trim(),
        email: form.email.trim(),
        password: form.password,
        institution: form.institution.trim(),
        experience_level: form.experience_level,
      });
      navigate('/dashboard', { replace: true });
    } catch (err) {
      setServerError(getApiError(err, 'Registration failed.'));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <PublicLayout>
      <div className="container" style={{ padding: '48px 20px' }}>
        <div className="card card-elevated" style={{ maxWidth: 540, margin: '0 auto', padding: 32 }}>
          <div className="flex items-center gap-3 mb-4">
            <div className="stat-icon">
              <UserPlus size={20} />
            </div>
            <div>
              <h1 style={{ fontSize: 24 }}>Create Student Account</h1>
              <p className="text-sm">Join the study and track your game engine journey.</p>
            </div>
          </div>

          {serverError && <div className="alert alert-error mb-4">{serverError}</div>}

          <form onSubmit={handleSubmit} className="flex-col gap-4" noValidate>
            <div className="form-group">
              <label className="form-label" htmlFor="reg-name">Full Name</label>
              <input
                id="reg-name"
                type="text"
                className="input"
                placeholder="e.g., Ananya Rao"
                value={form.full_name}
                onChange={(e) => setForm({ ...form, full_name: e.target.value })}
              />
              {errors.full_name && <span className="form-error">{errors.full_name}</span>}
            </div>

            <div className="form-group">
              <label className="form-label" htmlFor="reg-email">Email Address</label>
              <input
                id="reg-email"
                type="email"
                className="input"
                placeholder="you@university.edu"
                autoComplete="email"
                value={form.email}
                onChange={(e) => setForm({ ...form, email: e.target.value })}
              />
              {errors.email && <span className="form-error">{errors.email}</span>}
            </div>

            <div className="grid-2">
              <div className="form-group">
                <label className="form-label" htmlFor="reg-institution">Institution (optional)</label>
                <input
                  id="reg-institution"
                  type="text"
                  className="input"
                  placeholder="University / College"
                  value={form.institution}
                  onChange={(e) => setForm({ ...form, institution: e.target.value })}
                />
              </div>

              <div className="form-group">
                <label className="form-label" htmlFor="reg-exp">Prior Experience</label>
                <select
                  id="reg-exp"
                  className="select"
                  value={form.experience_level}
                  onChange={(e) => setForm({ ...form, experience_level: e.target.value })}
                >
                  <option value="complete_beginner">Complete Beginner</option>
                  <option value="some_programming">Some Programming</option>
                  <option value="basic_gamedev">Basic Game Dev</option>
                </select>
              </div>
            </div>

            <div className="grid-2">
              <div className="form-group">
                <label className="form-label" htmlFor="reg-pw">Password</label>
                <input
                  id="reg-pw"
                  type="password"
                  className="input"
                  placeholder="Min 8 chars, letter + number"
                  autoComplete="new-password"
                  value={form.password}
                  onChange={(e) => setForm({ ...form, password: e.target.value })}
                />
                {errors.password && <span className="form-error">{errors.password}</span>}
              </div>

              <div className="form-group">
                <label className="form-label" htmlFor="reg-cpw">Confirm Password</label>
                <input
                  id="reg-cpw"
                  type="password"
                  className="input"
                  placeholder="Re-enter password"
                  autoComplete="new-password"
                  value={form.confirm_password}
                  onChange={(e) => setForm({ ...form, confirm_password: e.target.value })}
                />
                {errors.confirm_password && (
                  <span className="form-error">{errors.confirm_password}</span>
                )}
              </div>
            </div>

            <button className="btn btn-primary w-full mt-2" type="submit" disabled={submitting}>
              {submitting ? 'Creating Account...' : 'Register & Start Learning'}
              {!submitting && <ArrowRight size={16} />}
            </button>
          </form>

          <p className="text-sm text-secondary mt-6" style={{ textAlign: 'center' }}>
            Already registered?{' '}
            <Link to="/login" style={{ color: '#ffffff', fontWeight: 600, textDecoration: 'underline', textUnderlineOffset: 3 }}>
              Log In
            </Link>
          </p>
        </div>
      </div>
    </PublicLayout>
  );
}
