import { useState } from 'react'
import { motion } from 'framer-motion'
import { Copy, Check, Download } from 'lucide-react'
import Button from './ui/Button'
import { api } from '../lib/api'

function CodeBlock({ code }) {
  const [copied, setCopied] = useState(false)

  async function copy() {
    await navigator.clipboard.writeText(code).catch(() => null)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  return (
    <div className="rounded-lg overflow-hidden font-mono text-xs mt-3">
      {/* En-tête style fenêtre macOS */}
      <div className="flex items-center justify-between px-4 py-2.5 bg-[#1C1C1E]">
        <div className="flex items-center gap-1.5">
          <span className="w-3 h-3 rounded-full bg-[#FF5F57]" />
          <span className="w-3 h-3 rounded-full bg-[#FFBD2E]" />
          <span className="w-3 h-3 rounded-full bg-[#28C840]" />
        </div>
        <button
          onClick={copy}
          className="text-[#8E8E93] hover:text-white transition-colors duration-150 outline-none"
          aria-label="Copier le code"
        >
          {copied
            ? <Check size={14} strokeWidth={1.75} className="text-[#28C840]" />
            : <Copy size={14} strokeWidth={1.75} />
          }
        </button>
      </div>
      <pre className="p-4 bg-[#0F1115] text-[#E8E8E8] overflow-x-auto leading-relaxed">
        <code>{code}</code>
      </pre>
    </div>
  )
}

export default function TestPreview({ tests, sessionId }) {
  const [downloading, setDownloading] = useState(false)
  const sorted = [...tests].sort((a, b) => a.priority_rank - b.priority_rank)

  function download() {
    setDownloading(true)
    const a = document.createElement('a')
    a.href = api.downloadUrl(sessionId)
    a.download = `security-tests-${sessionId.slice(0, 8)}.zip`
    a.click()
    setTimeout(() => setDownloading(false), 1500)
  }

  return (
    <div className="space-y-5">
      <div className="flex items-start justify-between gap-4">
        <div>
          <h2 className="font-display text-xl font-semibold text-text">Tests générés</h2>
          <p className="text-xs text-text-3 mt-0.5">
            {sorted.length} test(s) · triés par priorité de correction
          </p>
        </div>
        <Button onClick={download} loading={downloading}>
          <Download size={16} strokeWidth={1.75} />
          Télécharger le ZIP
        </Button>
      </div>

      <div className="space-y-4">
        {sorted.map((test, i) => (
          <motion.div
            key={test.id}
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.05, duration: 0.2 }}
            className="bg-bg-elev border border-border rounded-lg p-5"
          >
            <div className="flex items-center gap-3">
              {/* Badge de priorité */}
              <span className="w-6 h-6 rounded-full bg-accent-soft text-accent text-xs font-semibold flex items-center justify-center flex-shrink-0">
                {test.priority_rank}
              </span>
              <span className="font-mono text-sm font-medium text-text truncate">
                {test.class_name}.java
              </span>
            </div>

            {test.rationale && (
              <p className="text-xs text-text-3 mt-2 ml-9 leading-relaxed">{test.rationale}</p>
            )}

            <CodeBlock code={test.code} />
          </motion.div>
        ))}
      </div>
    </div>
  )
}
