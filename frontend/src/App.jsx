import { useState } from 'react'
import AuditControlPanel    from './components/AuditControlPanel'
import SystemConsole        from './components/SystemConsole'
import KpiRibbon            from './components/KpiRibbon'
import NegotiationBattlecard from './components/NegotiationBattlecard'
import ProcessingStats      from './components/ProcessingStats'

function SeverityPill({ severity }) {
  if (!severity) return null
  const colour = {
    CRITICAL: 'bg-severity-critical/20 text-severity-critical border-severity-critical/40',
    HIGH:     'bg-severity-high/20    text-severity-high    border-severity-high/40',
    MEDIUM:   'bg-severity-medium/20  text-severity-medium  border-severity-medium/40',
    LOW:      'bg-severity-low/20     text-severity-low     border-severity-low/40',
  }[severity] ?? 'bg-gray-800 text-gray-400 border-gray-700'

  return (
    <span className={`border text-[11px] font-bold font-mono rounded-full px-3 py-0.5 ${colour}`}>
      {severity}
    </span>
  )
}

export default function App() {
  const [isRunning, setIsRunning] = useState(false)
  const [result, setResult]       = useState(null)

  function handleAuditStart() {
    setIsRunning(true)
    setResult(null)
  }

  function handleAuditComplete(data) {
    setIsRunning(false)
    setResult(data)
  }

  return (
    <div className="min-h-screen bg-gray-950 flex flex-col">
      {/* ── Top bar ────────────────────────────────────────── */}
      <header className="border-b border-gray-800 bg-gray-900/80 backdrop-blur-sm sticky top-0 z-10">
        <div className="max-w-screen-xl mx-auto px-5 py-3 flex items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <span className="text-xl">🔍</span>
            <div>
              <h1 className="text-sm font-bold text-white leading-none">
                Contract Gap Analyzer
              </h1>
              <p className="text-[10px] text-gray-500 font-mono mt-0.5">
                Forensic Procurement Agent — ERP Migration Risk Engine
              </p>
            </div>
          </div>

          <div className="flex items-center gap-3">
            {isRunning && (
              <span className="text-[11px] font-mono text-monokai-yellow animate-pulse">
                ● ANALYZING
              </span>
            )}
            {result && <SeverityPill severity={result.severity} />}
            <div className="h-2 w-2 rounded-full bg-monokai-green animate-pulse" title="Backend connected" />
          </div>
        </div>
      </header>

      {/* ── Main grid ──────────────────────────────────────── */}
      <main className="flex-1 max-w-screen-xl mx-auto w-full px-5 py-5">
        <div className="grid grid-cols-1 lg:grid-cols-[380px_1fr] gap-5 items-start">

          {/* Left column: controls + console */}
          <div className="flex flex-col gap-5">
            <AuditControlPanel
              onAuditStart={handleAuditStart}
              onAuditComplete={handleAuditComplete}
              isRunning={isRunning}
            />
            <SystemConsole isRunning={isRunning} />
          </div>

          {/* Right column: KPI ribbon + battlecard */}
          <div className="flex flex-col gap-5">
            {(result || isRunning) ? (
              <>
                <KpiRibbon
                  metrics={result?.metrics}
                  parameters={result?.parameters}
                  riskScore={result?.risk_score}
                />
                <ProcessingStats result={result} />
                <NegotiationBattlecard result={result} />
              </>
            ) : (
              <EmptyState />
            )}
          </div>
        </div>
      </main>

      {/* ── Footer ─────────────────────────────────────────── */}
      <footer className="border-t border-gray-900 text-center text-[10px] text-gray-700 font-mono py-3">
        Contract Gap Analyzer · Configuration-Driven · Powered by Claude AI
      </footer>
    </div>
  )
}

function EmptyState() {
  return (
    <div className="panel flex flex-col items-center justify-center min-h-[480px] gap-4 text-center">
      <div className="text-5xl opacity-20">📊</div>
      <div>
        <p className="text-sm text-gray-400 font-semibold">No audit results yet</p>
        <p className="text-xs text-gray-600 font-mono mt-1 max-w-xs">
          Select a vendor, optionally upload documents, then click
          <span className="text-cyan-500"> Run Gap Analysis</span>.
        </p>
      </div>
      <div className="grid grid-cols-2 gap-3 w-full max-w-sm mt-2">
        {['Price Variance %', 'Consumption Delta %', 'SLA Breach Risk', 'Licensing Shift Risk'].map(kpi => (
          <div key={kpi} className="bg-gray-900 border border-gray-800 rounded-xl p-3 opacity-30">
            <p className="text-[10px] text-gray-500 font-mono">{kpi}</p>
            <p className="text-2xl font-bold text-gray-700 mt-1">—</p>
          </div>
        ))}
      </div>
    </div>
  )
}
