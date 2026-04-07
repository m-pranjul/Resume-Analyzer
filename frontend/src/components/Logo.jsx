export function Logo() {
  return (
    <div className="brand" aria-label="ResumeLens logo">
      <svg viewBox="0 0 64 64" className="brand-mark" role="img" aria-hidden="true">
        <defs>
          <linearGradient id="grad" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stopColor="#3b82f6" />
            <stop offset="100%" stopColor="#22c55e" />
          </linearGradient>
        </defs>
        <rect x="8" y="6" width="42" height="52" rx="8" fill="url(#grad)" opacity="0.95" />
        <circle cx="42" cy="42" r="12" fill="none" stroke="currentColor" strokeWidth="4" />
        <path d="M50 50L58 58" stroke="currentColor" strokeWidth="4" strokeLinecap="round" />
        <path d="M16 20h24M16 28h20M16 36h15" stroke="white" strokeWidth="3" strokeLinecap="round" />
      </svg>
      <div>
        <h1>ResumeLens</h1>
        <p className="subtitle">ATS resume analysis with practical suggestions.</p>
      </div>
    </div>
  )
}
