/**
 * KpiRibbon — dynamically renders a KPI card for every parameter returned
 * by the backend. Mirrors the weighted risk formula from app.py so users can
 * see exactly how each metric contributes to the composite score.
 */

// ── Mirrors backend weighted risk formula (app.py:115-148) ──────────────────
function calcNormalized(value, warn, critical) {
  if (value === null || value === undefined) return 0
  if (value >= critical) return 1.0
  if (value >= warn) return 0.5 + 0.5 * (value - warn) / Math.max(critical - warn, 1e-9)
  return 0.5 * value / Math.max(warn, 1e-9)
}

function calcContribution(value, param) {
  return param.weight * calcNormalized(value, param.threshold_warn, param.threshold_critical) * 100
}

// ── Per-parameter colour identity ────────────────────────────────────────────
const PARAM_COLORS = [
  '#a6e22e',  // green  — param 0
  '#e6db74',  // yellow — param 1
  '#66d9ef',  // cyan   — param 2
  '#f92672',  // red    — param 3
]

// ── Severity helpers ─────────────────────────────────────────────────────────
function getSeverityClass(value, param) {
  if (value === null || value === undefined) return 'border-gray-800 bg-gray-900/50'
  if (value >= param.threshold_critical) return 'border-severity-critical/60 bg-red-950/40'
  if (value >= param.threshold_warn)     return 'border-severity-medium/60 bg-yellow-950/30'
  return 'border-severity-low/60 bg-green-950/30'
}

function getValueClass(value, param) {
  if (value === null || value === undefined) return 'text-gray-500'
  if (value >= param.threshold_critical) return 'text-severity-critical'
  if (value >= param.threshold_warn)     return 'text-severity-medium'
  return 'text-severity-low'
}

function getBadge(value, param) {
  if (value === null || value === undefined) return { label: 'N/A', cls: 'bg-gray-800 text-gray-500' }
  if (value >= param.threshold_critical) return { label: 'CRITICAL', cls: 'bg-red-900 text-red-300' }
  if (value >= param.threshold_warn)     return { label: 'WARN',     cls: 'bg-yellow-900 text-yellow-300' }
  return { label: 'OK', cls: 'bg-green-900 text-green-300' }
}

function formatValue(value, param) {
  if (value === null || value === undefined) return '—'
  if (param.format === 'percent') return `${value.toFixed(1)}%`
  if (param.format === 'score')   return value.toFixed(2)
  return value.toFixed(2)
}

// ── Mini threshold bar (inside each card) ────────────────────────────────────
function MiniBar({ value, warn, critical }) {
  if (value === null || value === undefined) return null
  const pct = Math.min((value / critical) * 100, 100)
  const barClass = value >= critical ? 'bg-severity-critical'
    : value >= warn ? 'bg-severity-medium'
    : 'bg-severity-low'
  return (
    <div className="mt-2 h-1 w-full bg-gray-800 rounded-full overflow-hidden">
      <div
        className={`h-full rounded-full transition-all duration-700 ${barClass}`}
        style={{ width: `${pct}%` }}
      />
    </div>
  )
}

// ── Score decomposition section ───────────────────────────────────────────────
function ScoreDecomposition({ parameters, metrics, totalScore }) {
  const rows = parameters.map((param, i) => {
    const value    = metrics?.[param.key] ?? null
    const norm     = calcNormalized(value, param.threshold_warn, param.threshold_critical)
    const pts      = param.weight * norm * 100          // actual points earned
    const maxPts   = param.weight * 100                 // max possible for this param
    const fillPct  = (pts / maxPts) * 100               // how saturated the bar is
    const color    = PARAM_COLORS[i % PARAM_COLORS.length]
    return { param, value, norm, pts, maxPts, fillPct, color }
  })

  const severityLabel = totalScore >= 75 ? 'CRITICAL'
    : totalScore >= 50 ? 'HIGH'
    : totalScore >= 25 ? 'MEDIUM'
    : 'LOW'

  const severityColor = {
    CRITICAL: '#ef4444',
    HIGH:     '#f97316',
    MEDIUM:   '#eab308',
    LOW:      '#22c55e',
  }[severityLabel]

  return (
    <div className="mt-4 pt-4 border-t border-gray-800 space-y-3">

      {/* Header row */}
      <div className="flex items-center justify-between">
        <p className="text-[10px] font-mono uppercase tracking-widest text-gray-600">
          Score Decomposition
        </p>
        <div className="flex items-center gap-2">
          <span
            className="text-[9px] font-bold font-mono uppercase rounded-full px-2 py-0.5"
            style={{ backgroundColor: `${severityColor}20`, color: severityColor, border: `1px solid ${severityColor}40` }}
          >
            {severityLabel}
          </span>
          <span className="text-xl font-bold font-mono text-white leading-none">
            {totalScore}
            <span className="text-xs text-gray-500 font-normal">/100</span>
          </span>
        </div>
      </div>

      {/* One row per parameter */}
      {rows.map(({ param, value, norm, pts, maxPts, fillPct, color }) => (
        <div key={param.key}>
          {/* Label + values */}
          <div className="flex items-center justify-between mb-1 gap-2">
            <div className="flex items-center gap-1.5 min-w-0">
              <span
                className="inline-block w-1.5 h-1.5 rounded-full shrink-0"
                style={{ backgroundColor: color }}
              />
              <span className="text-[9px] font-mono text-gray-400 truncate">
                {param.label}
              </span>
            </div>

            {/* norm × weight formula — inline */}
            <div className="flex items-center gap-1 shrink-0 text-[9px] font-mono">
              <span className="text-gray-600">norm</span>
              <span className="text-gray-300">{norm.toFixed(2)}</span>
              <span className="text-gray-700">×</span>
              <span className="text-gray-600">w</span>
              <span className="text-gray-300">{param.weight}</span>
              <span className="text-gray-700">=</span>
              <span className="font-bold" style={{ color }}>{pts.toFixed(1)} pts</span>
              <span className="text-gray-700 ml-1">/ {maxPts.toFixed(0)} max</span>
            </div>
          </div>

          {/* Two-layer bar: gray = max capacity, colored = earned */}
          <div className="h-2 w-full bg-gray-800 rounded-full overflow-hidden">
            <div
              className="h-full rounded-full transition-all duration-700"
              style={{ width: `${fillPct}%`, backgroundColor: color }}
            />
          </div>
        </div>
      ))}

      {/* Composite total bar */}
      <div className="pt-1">
        <div className="flex items-center justify-between mb-1">
          <span className="text-[9px] font-mono text-gray-600 uppercase tracking-widest">Composite</span>
          <span className="text-[9px] font-mono text-gray-500">
            Σ(weight × norm) × 100
          </span>
        </div>
        <div className="h-2.5 w-full bg-gray-800 rounded-full overflow-hidden">
          <div
            className="h-full rounded-full transition-all duration-700"
            style={{ width: `${totalScore}%`, backgroundColor: severityColor }}
          />
        </div>
        <div className="flex justify-between mt-1 text-[9px] font-mono text-gray-700">
          <span>0</span>
          <span>25 MEDIUM</span>
          <span>50 HIGH</span>
          <span>75 CRITICAL</span>
          <span>100</span>
        </div>
      </div>
    </div>
  )
}

// ── Main export ───────────────────────────────────────────────────────────────
export default function KpiRibbon({ metrics, parameters, riskScore }) {
  if (!parameters?.length) return null

  return (
    <div className="panel">
      <div className="panel-header">
        <span className="w-1.5 h-4 bg-purple-500 rounded-full inline-block" />
        Risk KPI Ribbon
        <span className="ml-auto text-[10px] text-gray-600">
          {parameters.length} parameters
        </span>
      </div>

      {/* KPI cards grid */}
      <div className="grid grid-cols-2 gap-3">
        {parameters.map((param, i) => {
          const value  = metrics?.[param.key] ?? null
          const badge  = getBadge(value, param)
          const norm   = calcNormalized(value, param.threshold_warn, param.threshold_critical)
          const pts    = calcContribution(value, param)
          const color  = PARAM_COLORS[i % PARAM_COLORS.length]

          return (
            <div
              key={param.key}
              className={`rounded-xl border p-3 transition-all duration-300 ${getSeverityClass(value, param)}`}
            >
              {/* Label + badge */}
              <div className="flex items-start justify-between gap-1 mb-1">
                <span className="text-[11px] text-gray-400 font-mono leading-tight">
                  {param.label}
                </span>
                <span className={`text-[9px] font-bold uppercase rounded px-1.5 py-0.5 shrink-0 ${badge.cls}`}>
                  {badge.label}
                </span>
              </div>

              {/* Extracted value */}
              <div className={`text-2xl font-bold font-mono leading-none ${getValueClass(value, param)}`}>
                {formatValue(value, param)}
              </div>

              {/* Threshold legend */}
              <div className="mt-1 flex gap-2 text-[9px] text-gray-600 font-mono">
                <span>warn&gt;{param.threshold_warn}{param.unit === '%' ? '%' : ''}</span>
                <span>·</span>
                <span>crit&gt;{param.threshold_critical}{param.unit === '%' ? '%' : ''}</span>
                <span>·</span>
                <span>w={param.weight}</span>
              </div>

              {/* Progress bar (raw value vs critical) */}
              <MiniBar value={value} warn={param.threshold_warn} critical={param.threshold_critical} />

              {/* norm → contribution */}
              {value !== null && (
                <div className="mt-1.5 flex items-center justify-between text-[9px] font-mono">
                  <span className="text-gray-600">
                    norm <span style={{ color }}>{norm.toFixed(2)}</span>
                  </span>
                  <span className="text-gray-500">
                    <span className="text-white font-semibold">{pts.toFixed(1)}</span> pts
                  </span>
                </div>
              )}
            </div>
          )
        })}
      </div>

      {/* Score decomposition — shown when a run result is present */}
      {riskScore != null && (
        <ScoreDecomposition
          parameters={parameters}
          metrics={metrics}
          totalScore={riskScore}
        />
      )}
    </div>
  )
}
