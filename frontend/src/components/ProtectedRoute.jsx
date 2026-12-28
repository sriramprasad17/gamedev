import { Navigate, useLocation, Link } from 'react-router-dom';
import { ShieldAlert } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { LoadingState } from './UIStates';

export function ProtectedRoute({ children, requireAdmin = false }) {
  const { isAuthenticated, isAdmin, loading } = useAuth();
  const location = useLocation();

  if (loading) {
    return <LoadingState message="Verifying your session..." />;
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" state={{ from: location.pathname }} replace />;
  }

  if (requireAdmin && !isAdmin) {
    return (
      <div
        className="card animate-enter"
        style={{ maxWidth: 520, margin: '64px auto', textAlign: 'center', padding: 36 }}
      >
        <ShieldAlert size={36} color="#ffffff" style={{ margin: '0 auto 12px' }} />
        <h2>Administrator Access Required</h2>
        <p className="text-sm mt-2">
          Your account has Student permissions. This section is restricted to platform administrators.
        </p>
        <Link to="/dashboard" className="btn btn-primary mt-6">
          Return to Dashboard
        </Link>
      </div>
    );
  }

  return children;
}
