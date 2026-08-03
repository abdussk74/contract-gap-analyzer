import { useEffect, useRef, useState } from 'react'

// Monokai colour map per log level
const LEVEL_STYLE = {
  INFO:  'text-monokai-green',
  WARN:  'text-monokai-yellow',
  ERROR: 'text-monokai-red',
  DEBUG: 'text-monokai-blue',
}

const LEVEL_PREFIX = {
  INFO:  '●',
  WARN:  '▲',
  ERROR: '✖',
  DEBUG: '◆',
}

export default function SystemConsole({ isRunning }) {
  const [logs, setLogs]       = useState([])
  const [cursor, setCursor]   = useState(0)
  const [paused, setPaused]   = useState(false)
  const bottomRef             = useRef(null)
  const intervalRef           = useRef(null)

  useEffect(() => {
    function poll() {
      fetch(`/api/logs?since=${cursor}`)
        .then(r => r.json())
        .then(({ logs: newLogs, total }) => {
          if (newLogs.length) {
            setLogs(prev => [...prev, ...newLogs].slice(-500))
            setCursor(total)
          }
        })
        .catch(() => {/* backend not up yet */})
    }

    intervalRef.current = setInterval(poll, 500)
    return () => clearInterval(intervalRef.current)
  }, [cursor])

  // Auto-scroll unless user has manually scrolled up
  useEffect(() => {
    if (!paused) bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [logs, paused])

  function handleScroll(e) {
    const el = e.currentTarget
    const atBottom = el.scrollHeight - el.scrollTop - el.clientHeight < 40
    setPaused(!atBottom)
  }

  function clearConsole() {
    setLogs([])
  }

  return (
    <div className="panel flex flex-col h-72">
      {/* Header bar */}
      <div className="panel-header justify-between">
        <div className="flex items-center gap-2">
          <span className="w-1.5 h-4 bg-monokai-green rounded-full inline-block" />
          System Console
          {isRunning && (
            <span className="text-monokai-yellow animate-pulse-fast text-[10px] ml-1">
              ● LIVE
            </span>
          )}
        </div>
        <div className="flex items-center gap-3">
          {paused && (
            <span className="text-[10px] text-monokai-yellow">PAUSED ↑</span>
          )}
          <button
            onClick={() => { setPaused(false); bottomRef.current?.scrollIntoView() }}
            className="text-[10px] text-gray-600 hover:text-cyan-400 transition-colors"
          >
            ↓ end
          </button>
          <button
            onClick={clearConsole}
            className="text-[10px] text-gray-600 hover:text-red-400 transition-colors"
          >
            clear
          </button>
        </div>
      </div>

      {/* Terminal body */}
      <div
        onScroll={handleScroll}
        className="flex-1 overflow-y-auto font-mono text-[11px] leading-5
                   bg-monokai-bg rounded-lg px-3 py-2"
        style={{ fontFamily: '"JetBrains Mono", "Fira Code", monospace' }}
      >
        {logs.length === 0 ? (
          <p className="text-gray-600 italic mt-2">
            Waiting for backend events… Run an audit to start streaming.
          </p>
        ) : (
          logs.map((entry, i) => {
            const levelStyle = LEVEL_STYLE[entry.level] ?? 'text-monokai-text'
            const prefix     = LEVEL_PREFIX[entry.level] ?? '·'
            const time       = entry.ts ? entry.ts.slice(11, 23) : ''
            return (
              <div key={i} className="flex gap-2 hover:bg-monokai-surface/30 rounded px-1">
                <span className="text-gray-600 shrink-0 select-none">{time}</span>
                <span className={`${levelStyle} shrink-0 select-none w-4`}>{prefix}</span>
                <span className="text-monokai-text break-all">{entry.message}</span>
              </div>
            )
          })
        )}
        <div ref={bottomRef} />
      </div>
    </div>
  )
}
