import { useState } from 'react';
import { Link, useNavigate, useLocation } from 'react-router-dom';
import { LogIn, ArrowRight } from 'lucide-react';
import { PublicLayout } from '../layouts/PublicLayout';
import { useAuth } from '../context/AuthContext';
import { getApiError } from '../services/api';

export function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [form, setForm] = useState({ email: '', password: '' });
  const [errors, setErrors] = useState({});
  const [serverError, setServerError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const validate = () => {
    const next = {};
    if (!form.email.trim()) next.email = 'Email is required.';
    else if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(form.email.trim())) {
      next.email = 'Enter a valid email address.';
    }
    if (!form.password) next.password = 'Password is required.';
    setErrors(next);
    return Object.keys(next).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setServerError('');
    if (!validate()) return;
    setSubmitting(true);
    try {
      const user = await login(form.email.trim(), form.password);
      const target =
        location.state?.from || (user.role === 'admin' ? '/admin' : '/dashboard');
      navigate(target, { replace: true });
    } catch (err) {
      setServerError(getApiError(err, 'Invalid email or password.'));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <PublicLayout>
      <div className="container" style={{ padding: '64px 20px' }}>
        <div className="card card-elevated" style={{ maxWidth: 460, margin: '0 auto', padding: 32 }}>
          <div className="flex items-center gap-3 mb-4">
            <div className="stat-icon">
              <LogIn size={20} />
            </div>
            <div>
              <h1 style={{ fontSize: 24 }}>Welcome Back</h1>
              <p className="text-sm">Sign in to continue tracking your progression.</p>
            </div>
          </div>

          {serverError && <div className="alert alert-error mb-4">{serverError}</div>}

          <form onSubmit={handleSubmit} className="flex-col gap-4" noValidate>
            <div className="form-group">
              <label className="form-label" htmlFor="login-email">
                Email Address
              </label>
              <input
                id="login-email"
                type="email"
                className="input"
                placeholder="you@university.edu"
                autoComplete="email"
                value={form.email}
                onChange={(e) => setForm({ ...form, email: e.target.value })}
              />
              {errors.email && <span className="form-error">{errors.email}</span>}
            </div>

            <div className="form-group">
              <label className="form-label" htmlFor="login-password">
                Password
              </label>
              <input
                id="login-password"
                type="password"
                className="input"
                placeholder="Enter your password"
                autoComplete="current-password"
                value={form.password}
                onChange={(e) => setForm({ ...form, password: e.target.value })}
              />
              {errors.password && <span className="form-error">{errors.password}</span>}
            </div>

            <button className="btn btn-primary w-full mt-2" type="submit" disabled={submitting}>
              {submitting ? 'Signing In...' : 'Log In'}
              {!submitting && <ArrowRight size={16} />}
            </button>
          </form>

          <p className="text-sm text-secondary mt-6" style={{ textAlign: 'center' }}>
            New to GameDevLab?{' '}
            <Link to="/register" style={{ color: '#ffffff', fontWeight: 600, textDecoration: 'underline', textUnderlineOffset: 3 }}>
              Create a Student Account
            </Link>
          </p>
        </div>
      </div>
    </PublicLayout>
  );
}
