import { useEffect, useState } from 'react'
import { Cpu } from 'lucide-react'
import { api } from '../../lib/api'

export default function StatusBar() {
  const [info, setInfo] = useState(null)

  useEffect(() => {
    api.llmInfo().then(setInfo).catch(() => null)
  }, [])

  return (
    <footer className="fixed bottom-0 inset-x-0 z-40 h-8 flex items-center px-6 gap-3 border-t border-border bg-bg text-xs text-text-3">
      <Cpu size={12} strokeWidth={1.75} className="text-text-3" />
      {info
        ? <span>{info.provider} — {info.model}</span>
        : <span>LLM non connecté</span>
      }
    </footer>
  )
}
