import { useEffect, useRef, useState } from 'react'

const FILE_SLOTS = [
  { key: 'contract', label: 'Contract',       icon: '📄', hint: '.docx · .pdf · .txt' },
  { key: 'po',       label: 'Purchase Order', icon: '🧾', hint: '.docx · .pdf · .txt' },
  { key: 'ola',      label: 'OLA / SLA',      icon: '📋', hint: '.docx · .pdf · .txt' },
]

export default function AuditControlPanel({ onAuditStart, onAuditComplete, isRunning }) {
  const [vendors, setVendors]   = useState([])
  const [vendorId, setVendorId] = useState('')
  const [files, setFiles]       = useState({ contract: null, po: null, ola: null })
  const [error, setError]       = useState(null)
  const fileRefs = { contract: useRef(), po: useRef(), ola: useRef() }

  useEffect(() => {
    fetch('/api/vendors')
      .then(r => r.json())
      .then(data => {
        setVendors(data)
        if (data.length) setVendorId(data[0].id)
      })
      .catch(() => setError('Cannot reach backend — is Flask running on :5000?'))
  }, [])

  function handleFileChange(key, e) {
    const file = e.target.files?.[0] ?? null
    setFiles(prev => ({ ...prev, [key]: file }))
  }

  function clearFile(key) {
    setFiles(prev => ({ ...prev, [key]: null }))
    if (fileRefs[key].current) fileRefs[key].current.value = ''
  }

  async function handleSubmit(e) {
    e.preventDefault()
    setError(null)
    if (!vendorId) { setError('Select a vendor first.'); return }

    const fd = new FormData()
    fd.append('vendor_id', vendorId)
    Object.entries(files).forEach(([k, f]) => { if (f) fd.append(k, f) })

    onAuditStart()
    try {
      const res  = await fetch('/api/audit', { method: 'POST', body: fd })
      const data = await res.json()
      if (!res.ok) throw new Error(data.error ?? `HTTP ${res.status}`)
      onAuditComplete(data)
    } catch (err) {
      setError(err.message)
      onAuditComplete(null)
    }
  }

  const selectedVendor = vendors.find(v => v.id === vendorId)

  return (
    <div className="panel flex flex-col gap-4">
      <div className="panel-header">
        <span className="w-1.5 h-4 bg-cyan-500 rounded-full inline-block" />
        Audit Control Panel
      </div>

      {error && (
        <div className="bg-red-950 border border-red-800 text-red-300 text-xs rounded-lg px-3 py-2 font-mono">
          ⚠ {error}
        </div>
      )}

      <form onSubmit={handleSubmit} className="flex flex-col gap-5">
        {/* Vendor Select */}
        <div>
          <label className="block text-xs text-gray-400 mb-1.5 font-mono uppercase tracking-wider">
            Vendor
          </label>
          <select
            value={vendorId}
            onChange={e => setVendorId(e.target.value)}
            disabled={isRunning}
            className="w-full bg-gray-950 border border-gray-700 text-gray-100 text-sm
                       rounded-lg px-3 py-2.5 focus:outline-none focus:border-cyan-500
                       disabled:opacity-50 appearance-none"
          >
            {vendors.map(v => (
              <option key={v.id} value={v.id}>
                {v.name}
              </option>
            ))}
          </select>
          {selectedVendor && (
            <p className="mt-1 text-[11px] text-gray-500 font-mono">
              {selectedVendor.category}
            </p>
          )}
        </div>

        {/* Document Uploads */}
        <div>
          <label className="block text-xs text-gray-400 mb-2 font-mono uppercase tracking-wider">
            Documents (optional — enables LLM extraction)
          </label>
          <div className="flex flex-col gap-2">
            {FILE_SLOTS.map(({ key, label, icon, hint }) => (
              <div key={key} className="flex items-center gap-2">
                <label className="file-input-label flex-1 min-w-0">
                  <span className="text-base shrink-0">{icon}</span>
                  <span className="truncate">
                    {files[key] ? files[key].name : `${label} — ${hint}`}
                  </span>
                  <input
                    ref={fileRefs[key]}
                    type="file"
                    accept=".txt,.pdf,.doc,.docx,.md"
                    className="hidden"
                    disabled={isRunning}
                    onChange={e => handleFileChange(key, e)}
                  />
                </label>
                {files[key] && (
                  <button
                    type="button"
                    onClick={() => clearFile(key)}
                    className="text-gray-600 hover:text-red-400 transition-colors text-lg leading-none shrink-0"
                    title="Clear"
                  >
                    ×
                  </button>
                )}
              </div>
            ))}
          </div>
          <p className="mt-2 text-[11px] text-gray-600 font-mono">
            Without documents, vendor baseline mock data is used.
          </p>
        </div>

        {/* Submit */}
        <button type="submit" disabled={isRunning || !vendorId} className="btn-primary w-full justify-center">
          {isRunning ? (
            <>
              <span className="inline-block w-3 h-3 border-2 border-white border-t-transparent
                               rounded-full animate-spin" />
              Analyzing…
            </>
          ) : (
            <>
              <span>⚡</span>
              Run Gap Analysis
            </>
          )}
        </button>
      </form>
    </div>
  )
}
