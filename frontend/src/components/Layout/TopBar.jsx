import { Moon, Sun, ShieldCheck } from 'lucide-react'
import { useState, useEffect } from 'react'
import GlassPanel from '../ui/GlassPanel'

export default function TopBar() {
  const [dark, setDark] = useState(() => {
    return localStorage.getItem('theme') === 'dark'
  })

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', dark ? 'dark' : 'light')
    localStorage.setItem('theme', dark ? 'dark' : 'light')
  }, [dark])

  return (
    <GlassPanel
      as="header"
      className="fixed top-0 inset-x-0 z-50 h-14 flex items-center justify-between px-6"
    >
      <div className="flex items-center gap-2">
        <ShieldCheck size={20} strokeWidth={1.75} className="text-accent" />
        <span className="font-display font-semibold text-text">SecReGen</span>
      </div>

      <button
        onClick={() => setDark((d) => !d)}
        aria-label="Basculer le mode sombre"
        className="w-8 h-8 flex items-center justify-center rounded-md text-text-3 hover:text-text hover:bg-accent-soft transition-colors duration-150 outline-none focus-visible:shadow-focus"
      >
        {dark
          ? <Sun size={16} strokeWidth={1.75} />
          : <Moon size={16} strokeWidth={1.75} />
        }
      </button>
    </GlassPanel>
  )
}
