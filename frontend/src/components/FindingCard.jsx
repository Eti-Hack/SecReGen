import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { ChevronDown } from 'lucide-react'
import Badge from './ui/Badge'

export default function FindingCard({ finding, selected, onToggle, index }) {
  const [expanded, setExpanded] = useState(false)
  const hasDetails = Object.keys(finding.details ?? {}).length > 0

  return (
    <motion.div
      initial={{ opacity: 0, y: 6 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: index * 0.04, duration: 0.2 }}
      className={[
        'rounded-lg border p-4 transition-colors duration-150',
        selected ? 'border-accent bg-accent-soft' : 'border-border bg-bg-elev',
      ].join(' ')}
    >
      <div className="flex items-start gap-3">
        <input
          type="checkbox"
          checked={selected}
          onChange={onToggle}
          className="mt-0.5 w-4 h-4 flex-shrink-0 accent-[var(--color-accent)] cursor-pointer"
        />

        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 flex-wrap">
            <Badge severity={finding.severity} />
            <span className="text-sm font-medium text-text leading-snug">{finding.title}</span>
          </div>
          <p className="text-xs text-text-3 mt-1.5 leading-relaxed">{finding.description}</p>

          <AnimatePresence>
            {expanded && hasDetails && (
              <motion.div
                initial={{ height: 0, opacity: 0 }}
                animate={{ height: 'auto', opacity: 1 }}
                exit={{ height: 0, opacity: 0 }}
                transition={{ duration: 0.2 }}
                className="overflow-hidden"
              >
                <div className="mt-3 font-mono text-xs bg-[#0F1115] text-[#E8E8E8] rounded px-3 py-2 space-y-0.5">
                  {Object.entries(finding.details).map(([k, v]) => (
                    <div key={k}>
                      <span className="text-[#8E8E93]">{k}: </span>
                      <span>{String(v)}</span>
                    </div>
                  ))}
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </div>

        {hasDetails && (
          <button
            onClick={() => setExpanded((e) => !e)}
            className="flex-shrink-0 text-text-3 hover:text-text transition-colors outline-none focus-visible:shadow-focus rounded"
          >
            <motion.span
              animate={{ rotate: expanded ? 180 : 0 }}
              transition={{ duration: 0.2 }}
              className="block"
            >
              <ChevronDown size={16} strokeWidth={1.75} />
            </motion.span>
          </button>
        )}
      </div>
    </motion.div>
  )
}
