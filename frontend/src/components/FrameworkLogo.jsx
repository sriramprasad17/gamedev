export function FrameworkLogo({ slug, size = 40 }) {
  const common = { width: size, height: size, viewBox: '0 0 48 48', fill: 'none' };

  if (slug === 'unity') {
    return (
      <svg {...common} aria-label="Unity logo">
        <rect width="48" height="48" rx="12" fill="#141414" stroke="rgba(255,255,255,0.22)" />
        <path d="M24 10L36 17V31L24 38L12 31V17L24 10Z" stroke="#ffffff" strokeWidth="2.2" strokeLinejoin="round" />
        <path d="M24 24L36 17M24 24L12 17M24 24V38" stroke="#a1a1aa" strokeWidth="2" strokeLinecap="round" />
      </svg>
    );
  }

  if (slug === 'unreal-engine') {
    return (
      <svg {...common} aria-label="Unreal Engine logo">
        <rect width="48" height="48" rx="12" fill="#141414" stroke="rgba(255,255,255,0.22)" />
        <circle cx="24" cy="24" r="13.5" stroke="#a1a1aa" strokeWidth="1.9" />
        <path d="M18 17.5V27C18 30 20.2 31.8 23.2 31.8C26.2 31.8 28.4 30 28.4 27V17.5" stroke="#ffffff" strokeWidth="2.6" strokeLinecap="round" />
        <circle cx="29.8" cy="17.5" r="1.4" fill="#ffffff" />
      </svg>
    );
  }

  if (slug === 'godot') {
    return (
      <svg {...common} aria-label="Godot logo">
        <rect width="48" height="48" rx="12" fill="#141414" stroke="rgba(255,255,255,0.22)" />
        <path d="M14 21V28C14 33 18.5 36.5 24 36.5C29.5 36.5 34 33 34 28V21L30 16L27 18.5L24 14.5L21 18.5L18 16L14 21Z" stroke="#ffffff" strokeWidth="2.1" strokeLinejoin="round" />
        <circle cx="19.5" cy="25.5" r="2.1" fill="#ffffff" />
        <circle cx="28.5" cy="25.5" r="2.1" fill="#ffffff" />
        <path d="M18 31H30" stroke="#a1a1aa" strokeWidth="2" strokeLinecap="round" />
      </svg>
    );
  }

  return (
    <svg {...common} aria-label="Cocos2d logo">
      <rect width="48" height="48" rx="12" fill="#141414" stroke="rgba(255,255,255,0.22)" />
      <path d="M14 28C14 20.5 19.5 14 27 14C31 14 34 15.8 35.2 18.8C32.4 17.5 28.5 18 25.5 20.8C22 24 21.5 29.2 24.4 33C20.5 34.4 14 33.2 14 28Z" stroke="#ffffff" strokeWidth="2.1" strokeLinejoin="round" fill="rgba(255,255,255,0.12)" />
      <circle cx="29.5" cy="25.5" r="2.8" fill="#ffffff" />
    </svg>
  );
}
