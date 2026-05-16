import { useState } from 'react'
import { AnimatePresence, motion } from 'framer-motion'
import { AlertCircle, ShieldCheck } from 'lucide-react'
import FindingCard from './FindingCard'
import Badge from './ui/Badge'
import Button from './ui/Button'
import { api } from '../lib/api'

const SEVERITY_ORDER = { CRITICAL: 0, HIGH: 1, MEDIUM: 2, LOW: 3 }

export default function FindingsList({ session, onTestsGenerated }) {
  const findings = [...(session.findings ?? [])].sort(
    (a, b) => (SEVERITY_ORDER[a.severity] ?? 4) - (SEVERITY_ORDER[b.severity] ?? 4)
  )

  const [selected, setSelected] = useState(() => new Set(findings.map((f) => f.id)))
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const allSelected = selected.size === findings.length
  const counts = findings.reduce((acc, f) => {
    acc[f.severity] = (acc[f.severity] || 0) + 1
    return acc
  }, {})

  function toggle(id) {
    setSelected((s) => {
      const next = new Set(s)
      next.has(id) ? next.delete(id) : next.add(id)
      return next
    })
  }

  async function generate() {
    setLoading(true)
    setError(null)
    try {
      const result = await api.generateTests(session.session_id, [...selected])
      onTestsGenerated(result.tests)
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  if (findings.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center gap-3 py-20 text-text-3">
        <ShieldCheck size={36} strokeWidth={1.75} className="text-low" />
        <p className="font-medium text-text">Aucune vulnérabilité détectée</p>
        <p className="text-sm">Cet APK ne présente pas de problèmes connus dans les catégories analysées.</p>
      </div>
    )
  }

  return (
    <div className="space-y-5">
      {/* En-tête session */}
      <div className="flex items-start justify-between gap-4">
        <div>
          <h2 className="font-display text-xl font-semibold text-text">{session.app_name}</h2>
          <p className="text-xs text-text-3 mt-0.5">{session.package_name}</p>
        </div>
        <div className="flex items-center gap-1.5 flex-wrap justify-end">
          {Object.entries(counts).map(([sev, n]) => (
            <Badge key={sev} severity={sev} label={`${n} ${sev}`} />
          ))}
        </div>
      </div>

      {/* Barre de sélection */}
      <div className="flex items-center justify-between py-2 border-b border-border">
        <button
          onClick={() => setSelected(allSelected ? new Set() : new Set(findings.map((f) => f.id)))}
          className="text-xs text-accent hover:text-accent-hover transition-colors outline-none focus-visible:underline"
        >
          {allSelected ? 'Tout déselectionner' : 'Tout sélectionner'}
        </button>
        <span className="text-xs text-text-3">{selected.size} / {findings.length} sélectionné(s)</span>
      </div>

      {/* Liste */}
      <div className="space-y-2">
        {findings.map((f, i) => (
          <FindingCard
            key={f.id}
            finding={f}
            selected={selected.has(f.id)}
            onToggle={() => toggle(f.id)}
            index={i}
          />
        ))}
      </div>

      {/* Erreur + action */}
      <AnimatePresence>
        {error && (
          <motion.div
            initial={{ opacity: 0, y: 4 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0 }}
            className="flex items-center gap-2 text-critical text-sm"
          >
            <AlertCircle size={16} strokeWidth={1.75} />
            {error}
          </motion.div>
        )}
      </AnimatePresence>

      <div className="flex justify-end pt-1">
        <Button onClick={generate} loading={loading} disabled={selected.size === 0}>
          Générer les tests ({selected.size})
        </Button>
      </div>
    </div>
  )
}
