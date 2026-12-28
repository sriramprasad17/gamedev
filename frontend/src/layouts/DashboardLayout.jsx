import { useState } from 'react';
import { NavLink, Link, useNavigate } from 'react-router-dom';
import {
  Gamepad2,
  LayoutDashboard,
  Layers,
  ClipboardCheck,
  BarChart3,
  Scale,
  MessageSquarePlus,
  UserCircle2,
  ShieldCheck,
  LogOut,
  Menu,
  X,
  History,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export function DashboardLayout({ children, title, subtitle, actions }) {
  const { user, isAdmin, logout } = useAuth();
  const navigate = useNavigate();
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const handleLogout = async () => {
    await logout();
    navigate('/');
  };

  const navItems = [
    { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
    { to: '/frameworks', label: 'Frameworks', icon: Layers },
    { to: '/progress', label: 'Progress History', icon: History },
    { to: '/assessments', label: 'Assessments', icon: ClipboardCheck },
    { to: '/analytics', label: 'My Analytics', icon: BarChart3 },
    { to: '/comparison', label: 'Comparison', icon: Scale },
    { to: '/feedback', label: 'Feedback', icon: MessageSquarePlus },
    { to: '/profile', label: 'Profile', icon: UserCircle2 },
  ];

  const closeSidebar = () => setSidebarOpen(false);

  return (
    <div className="app-shell">
      <div
        className={`sidebar-backdrop ${sidebarOpen ? 'open' : ''}`}
        onClick={closeSidebar}
      />

      <aside className={`sidebar ${sidebarOpen ? 'open' : ''}`}>
        <div className="sidebar-brand">
          <Link to="/" className="flex items-center gap-3" onClick={closeSidebar}>
            <div className="brand-mark">
              <Gamepad2 size={18} />
            </div>
            <div>
              <div style={{ fontFamily: 'var(--font-display)', fontWeight: 700, fontSize: 16 }}>
                GameDevLab
              </div>
              <div className="text-xs text-muted" style={{ marginTop: -2 }}>
                {isAdmin ? 'Admin Console' : 'Student Portal'}
              </div>
            </div>
          </Link>
          <button
            className="btn btn-ghost btn-sm mobile-menu-btn"
            style={{ marginLeft: 'auto', padding: 6 }}
            onClick={closeSidebar}
            aria-label="Close navigation"
          >
            <X size={18} />
          </button>
        </div>

        <nav className="sidebar-nav" aria-label="Primary navigation">
          <div className="nav-section-label">Learning Workspace</div>
          {navItems.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              onClick={closeSidebar}
              className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}
            >
              <Icon size={17} />
              <span>{label}</span>
            </NavLink>
          ))}

          {isAdmin && (
            <>
              <div className="nav-section-label">Administration</div>
              <NavLink
                to="/admin"
                onClick={closeSidebar}
                className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}
              >
                <ShieldCheck size={17} />
                <span>Admin Dashboard</span>
              </NavLink>
            </>
          )}
        </nav>

        <div className="sidebar-footer">
          <div
            className="flex items-center gap-3"
            style={{
              padding: '8px 10px',
              borderRadius: 'var(--radius-md)',
              background: 'rgba(255,255,255,0.04)',
              border: '1px solid rgba(255,255,255,0.08)',
            }}
          >
            <div
              style={{
                width: 34,
                height: 34,
                borderRadius: '50%',
                background: '#ffffff',
                color: '#050505',
                display: 'grid',
                placeItems: 'center',
                fontWeight: 700,
                fontSize: 13,
                flexShrink: 0,
              }}
            >
              {(user?.full_name || 'U').slice(0, 1).toUpperCase()}
            </div>
            <div style={{ minWidth: 0, flex: 1 }}>
              <div
                className="text-sm font-semibold"
                style={{ overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}
              >
                {user?.full_name}
              </div>
              <div className="text-xs text-muted" style={{ textTransform: 'capitalize' }}>
                {user?.role}
              </div>
            </div>
          </div>

          <button className="btn btn-secondary btn-sm w-full" onClick={handleLogout}>
            <LogOut size={15} />
            Log Out
          </button>
        </div>
      </aside>

      <div className="app-main">
        <header className="app-topbar">
          <div className="flex items-center gap-3">
            <button
              className="btn btn-secondary btn-sm mobile-menu-btn"
              onClick={() => setSidebarOpen(true)}
              aria-label="Open menu"
            >
              <Menu size={18} />
            </button>
            <span className="text-sm text-secondary" style={{ fontWeight: 500 }}>
              {title || 'GameDevLab'}
            </span>
          </div>

          <div className="flex items-center gap-2">
            {isAdmin && (
              <span className="badge badge-purple">
                <ShieldCheck size={12} /> Admin
              </span>
            )}
            <Link to="/frameworks" className="btn btn-primary btn-sm">
              Explore Frameworks
            </Link>
          </div>
        </header>

        <main className="app-content">
          {(title || actions) && (
            <div className="page-header">
              <div>
                {title && <h1 className="page-title">{title}</h1>}
                {subtitle && <p className="page-subtitle">{subtitle}</p>}
              </div>
              {actions && <div className="flex items-center gap-2 flex-wrap">{actions}</div>}
            </div>
          )}
          {children}
        </main>
      </div>
    </div>
  );
}
