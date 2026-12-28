import { Link } from 'react-router-dom';
import { Gamepad2, ArrowRight } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export function PublicLayout({ children }) {
  const { isAuthenticated, isAdmin } = useAuth();

  return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column', position: 'relative' }}>
      <header className="public-nav">
        <div className="container public-nav-inner">
          <Link to="/" className="flex items-center gap-3">
            <div className="brand-mark">
              <Gamepad2 size={18} />
            </div>
            <div>
              <div style={{ fontFamily: 'var(--font-display)', fontWeight: 700, fontSize: 16 }}>
                GameDevLab
              </div>
              <div className="text-xs text-muted" style={{ marginTop: -2 }}>
                Learning Progression Analysis
              </div>
            </div>
          </Link>

          <nav className="public-nav-links">
            <a href="/#about">About</a>
            <a href="/#objectives">Objectives</a>
            <a href="/#frameworks">Frameworks</a>
            <Link to="/comparison">Comparison</Link>
          </nav>

          <div className="flex items-center gap-2">
            {isAuthenticated ? (
              <Link
                to={isAdmin ? '/admin' : '/dashboard'}
                className="btn btn-primary btn-sm"
              >
                Open {isAdmin ? 'Admin' : 'Dashboard'} <ArrowRight size={15} />
              </Link>
            ) : (
              <>
                <Link to="/login" className="btn btn-ghost btn-sm">
                  Log In
                </Link>
                <Link to="/register" className="btn btn-primary btn-sm">
                  Register
                </Link>
              </>
            )}
          </div>
        </div>
      </header>

      <main style={{ flex: 1, position: 'relative' }}>{children}</main>

      <footer className="public-footer" style={{ position: 'relative', zIndex: 1 }}>
        <div className="container">
          <div className="flex justify-between flex-wrap gap-6" style={{ paddingBottom: 24 }}>
            <div style={{ maxWidth: 420 }}>
              <div className="flex items-center gap-3 mb-3">
                <div className="brand-mark" style={{ width: 30, height: 30 }}>
                  <Gamepad2 size={16} />
                </div>
                <strong style={{ fontFamily: 'var(--font-display)', fontSize: 16 }}>
                  GameDevLab
                </strong>
              </div>
              <p className="text-sm">
                B.Tech CSE Capstone Research Platform for objectively evaluating beginner
                learning progression across Unity, Unreal Engine, Godot, and Cocos2d.
              </p>
            </div>
            <div className="flex gap-6 flex-wrap text-sm text-secondary">
              <div className="flex-col gap-2">
                <strong style={{ color: '#fafafa', marginBottom: 4 }}>Platform</strong>
                <Link to="/frameworks">Frameworks</Link>
                <Link to="/comparison">Comparison Data</Link>
                <Link to="/register">Create Account</Link>
              </div>
              <div className="flex-col gap-2">
                <strong style={{ color: '#fafafa', marginBottom: 4 }}>Stack</strong>
                <span>React + Vite + Chart.js</span>
                <span>Python Flask REST API</span>
                <span>MySQL + SQLAlchemy ORM</span>
              </div>
            </div>
          </div>
          <div
            className="text-xs text-muted flex justify-between flex-wrap gap-2"
            style={{ borderTop: '1px solid var(--border-subtle)', paddingTop: 18 }}
          >
            <span>© 2026 Beginner Game Development Framework Learning Progression Analysis</span>
            <span>Academic Research &amp; Capstone Evaluation Build</span>
          </div>
        </div>
      </footer>
    </div>
  );
}
