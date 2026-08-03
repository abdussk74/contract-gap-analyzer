import ReactMarkdown from 'react-markdown'

const SEVERITY_CONFIG = {
  CRITICAL: { ring: 'ring-severity-critical',  bg: 'bg-red-950/60',    text: 'text-severity-critical',  icon: '🔴', glow: 'shadow-red-900/50' },
  HIGH:     { ring: 'ring-severity-high',       bg: 'bg-orange-950/60', text: 'text-severity-high',      icon: '🟠', glow: 'shadow-orange-900/50' },
  MEDIUM:   { ring: 'ring-severity-medium',     bg: 'bg-yellow-950/60', text: 'text-severity-medium',    icon: '🟡', glow: 'shadow-yellow-900/50' },
  LOW:      { ring: 'ring-severity-low',        bg: 'bg-green-950/60',  text: 'text-severity-low',       icon: '🟢', glow: 'shadow-green-900/50' },
}

function RiskGauge({ score }) {
  const pct = Math.min(score, 100)
  const cfg = score >= 75 ? SEVERITY_CONFIG.CRITICAL
    : score >= 50 ? SEVERITY_CONFIG.HIGH
    : score >= 25 ? SEVERITY_CONFIG.MEDIUM
    : SEVERITY_CONFIG.LOW

  // Arc SVG — 180° half-circle gauge
  const radius = 54
  const circumference = Math.PI * radius
  const dash = (pct / 100) * circumference

  return (
    <div className="flex flex-col items-center gap-1">
      <svg width="140" height="78" viewBox="0 0 140 78">
        {/* Track */}
        <path
          d="M 10 70 A 60 60 0 0 1 130 70"
          fill="none" stroke="#1f2937" strokeWidth="10" strokeLinecap="round"
        />
        {/* Fill */}
        <path
          d="M 10 70 A 60 60 0 0 1 130 70"
          fill="none"
          stroke="currentColor"
          strokeWidth="10"
          strokeLinecap="round"
          strokeDasharray={`${dash} ${circumference}`}
          className={cfg.text}
          style={{ transition: 'stroke-dasharray 0.8s ease' }}
        />
        {/* Score label */}
        <text x="70" y="65" textAnchor="middle" className="font-mono" fontSize="22" fontWeight="bold" fill="currentColor">
          <tspan className={cfg.text} fill="currentColor">{score}</tspan>
        </text>
        <text x="70" y="76" textAnchor="middle" fontSize="9" fill="#6b7280">/100</text>
      </svg>
    </div>
  )
}

export default function NegotiationBattlecard({ result }) {
  if (!result) {
    return (
      <div className="panel flex flex-col items-center justify-center h-full min-h-48 text-gray-700 gap-2">
        <span className="text-3xl">🛡️</span>
        <p className="text-xs font-mono">Run an audit to generate a battlecard</p>
      </div>
    )
  }

  const { vendor_name, risk_score, severity, battlecard, doc_type, data_source, run_id, timestamp } = result
  const cfg = SEVERITY_CONFIG[severity] ?? SEVERITY_CONFIG.LOW

  return (
    <div className={`panel flex flex-col gap-4 ring-1 shadow-xl ${cfg.ring} ${cfg.glow}`}>
      {/* Header */}
      <div className="panel-header justify-between">
        <div className="flex items-center gap-2">
          <span className="w-1.5 h-4 bg-orange-500 rounded-full inline-block" />
          Negotiation Battlecard
        </div>
        <span className="text-[9px] text-gray-700 font-mono">{run_id}</span>
      </div>

      {/* Vendor + score row */}
      <div className={`rounded-xl ${cfg.bg} p-4 flex items-center justify-between gap-4`}>
        <div className="min-w-0">
          <p className="text-[10px] text-gray-500 font-mono uppercase tracking-wider mb-0.5">Vendor</p>
          <p className="text-base font-bold text-white leading-tight truncate">{vendor_name}</p>
          <div className="mt-2 flex flex-wrap gap-2">
            <span className="text-[10px] font-mono bg-gray-900 text-gray-400 rounded px-2 py-0.5">
              {doc_type}
            </span>
            <span className="text-[10px] font-mono bg-gray-900 text-gray-500 rounded px-2 py-0.5">
              {data_source === 'mock_profile' ? '⚠ mock data' : '📄 extracted'}
            </span>
          </div>
        </div>

        <div className="shrink-0 flex flex-col items-center gap-0.5">
          <RiskGauge score={risk_score} />
          <span className={`text-xs font-bold font-mono uppercase ${cfg.text}`}>
            {cfg.icon} {severity}
          </span>
        </div>
      </div>

      {/* Battlecard markdown */}
      <div>
        <p className="text-[10px] font-mono uppercase tracking-widest text-gray-600 mb-2">
          Remediation Actions
        </p>
        <div className="prose prose-invert prose-sm max-w-none
                        prose-p:text-gray-300 prose-li:text-gray-300
                        prose-strong:text-cyan-300 prose-strong:font-semibold
                        prose-ul:my-1 prose-li:my-0.5
                        text-[13px] leading-relaxed">
          <ReactMarkdown>{battlecard}</ReactMarkdown>
        </div>
      </div>

      {/* Footer */}
      <div className="border-t border-gray-800 pt-2 flex justify-between text-[10px] text-gray-700 font-mono">
        <span>Generated {new Date(timestamp).toLocaleString()}</span>
        <span>Contract Gap Analyzer</span>
      </div>
    </div>
  )
}
