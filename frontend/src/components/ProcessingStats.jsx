export default function ProcessingStats({ result }) {
  if (!result) return null

  const { processing_time_seconds, llm_cost_usd, token_usage } = result

  // If all are zero/absent (pure mock run), skip the panel
  if (!token_usage?.total_tokens && !processing_time_seconds) return null

  const formatCost = (usd) => {
    if (usd === 0) return '$0.00'
    if (usd < 0.001) return `$${(usd * 1000).toFixed(4)}m`  // show in milli-dollars
    return `$${usd.toFixed(4)}`
  }

  const isMock = token_usage?.total_tokens === 0

  return (
    <div className="panel py-3 px-4">
      <div className="flex items-center justify-between flex-wrap gap-3">
        <p className="text-[10px] font-mono uppercase tracking-widest text-gray-600">
          Processing Stats
        </p>
        {isMock && (
          <span className="text-[10px] font-mono text-yellow-600 bg-yellow-950/40 rounded px-2 py-0.5">
            ⚠ mock — no LLM calls
          </span>
        )}
      </div>

      <div className="mt-2 grid grid-cols-3 gap-3">
        {/* Time */}
        <div className="bg-gray-900/80 rounded-lg p-2.5 text-center">
          <p className="text-[9px] font-mono text-gray-600 uppercase tracking-wider mb-1">Time</p>
          <p className="text-base font-bold font-mono text-monokai-blue leading-none">
            {processing_time_seconds != null ? `${processing_time_seconds}s` : '—'}
          </p>
          <p className="text-[9px] text-gray-700 font-mono mt-0.5">wall clock</p>
        </div>

        {/* Cost */}
        <div className="bg-gray-900/80 rounded-lg p-2.5 text-center">
          <p className="text-[9px] font-mono text-gray-600 uppercase tracking-wider mb-1">API Cost</p>
          <p className="text-base font-bold font-mono text-monokai-green leading-none">
            {llm_cost_usd != null ? formatCost(llm_cost_usd) : '—'}
          </p>
          <p className="text-[9px] text-gray-700 font-mono mt-0.5">claude-sonnet-4-6</p>
        </div>

        {/* Tokens */}
        <div className="bg-gray-900/80 rounded-lg p-2.5 text-center">
          <p className="text-[9px] font-mono text-gray-600 uppercase tracking-wider mb-1">Tokens</p>
          <p className="text-base font-bold font-mono text-monokai-yellow leading-none">
            {token_usage?.total_tokens != null
              ? token_usage.total_tokens.toLocaleString()
              : '—'}
          </p>
          <p className="text-[9px] text-gray-700 font-mono mt-0.5">
            {token_usage
              ? `${token_usage.input_tokens.toLocaleString()} in / ${token_usage.output_tokens.toLocaleString()} out`
              : ''}
          </p>
        </div>
      </div>
    </div>
  )
}
