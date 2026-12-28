import { AlertCircle, Inbox } from 'lucide-react';

export function LoadingState({ message = 'Loading data...' }) {
  return (
    <div
      className="flex flex-col items-center justify-center gap-3 animate-fade"
      style={{ padding: '64px 20px' }}
    >
      <div className="spinner" />
      <p className="text-sm text-secondary">{message}</p>
    </div>
  );
}

export function ErrorState({ message, onRetry }) {
  return (
    <div className="card animate-enter" style={{ padding: '32px', textAlign: 'center' }}>
      <AlertCircle size={32} color="#ffffff" style={{ margin: '0 auto 12px' }} />
      <h3 style={{ fontSize: 18 }}>Unable to load data</h3>
      <p className="text-sm mt-2" style={{ maxWidth: 460, margin: '8px auto 0' }}>
        {message}
      </p>
      {onRetry && (
        <button className="btn btn-secondary btn-sm mt-4" onClick={onRetry}>
          Try Again
        </button>
      )}
    </div>
  );
}

export function EmptyState({ icon: Icon = Inbox, title, description, action }) {
  return (
    <div
      className="card flex flex-col items-center justify-center animate-enter"
      style={{
        padding: '48px 24px',
        textAlign: 'center',
        borderStyle: 'dashed',
      }}
    >
      <div
        style={{
          width: 48,
          height: 48,
          borderRadius: 14,
          background: 'rgba(255,255,255,0.06)',
          border: '1px solid rgba(255,255,255,0.12)',
          display: 'grid',
          placeItems: 'center',
          marginBottom: 14,
          color: '#e4e4e7',
        }}
      >
        <Icon size={22} />
      </div>
      <h3 style={{ fontSize: 17 }}>{title}</h3>
      {description && (
        <p className="text-sm mt-2" style={{ maxWidth: 440 }}>
          {description}
        </p>
      )}
      {action && <div className="mt-4">{action}</div>}
    </div>
  );
}
