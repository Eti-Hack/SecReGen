import { useState } from 'react'
import { AnimatePresence, motion } from 'framer-motion'
import { ChevronLeft } from 'lucide-react'
import AppShell from './components/Layout/AppShell'
import UploadZone from './components/UploadZone'
import FindingsList from './components/FindingsList'
import TestPreview from './components/TestPreview'

const STEPS = ['upload', 'findings', 'tests']

const fadeSlide = {
  initial: { opacity: 0, y: 12 },
  animate: { opacity: 1, y: 0 },
  exit:    { opacity: 0, y: -8 },
  transition: { duration: 0.2 },
}

export default function App() {
  const [step, setStep]       = useState('upload')
  const [session, setSession] = useState(null)
  const [tests, setTests]     = useState([])

  function onAnalyzed(data) {
    setSession(data)
    setStep('findings')
  }

  function onTestsGenerated(generatedTests) {
    setTests(generatedTests)
    setStep('tests')
  }

  function goBack() {
    setStep(step === 'tests' ? 'findings' : 'upload')
  }

  return (
    <AppShell>
      {/* Bouton retour */}
      <AnimatePresence>
        {step !== 'upload' && (
          <motion.button
            key="back"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={goBack}
            className="mt-6 mb-1 flex items-center gap-1 text-sm text-text-3 hover:text-text transition-colors outline-none focus-visible:shadow-focus rounded"
          >
            <ChevronLeft size={16} strokeWidth={1.75} />
            Retour
          </motion.button>
        )}
      </AnimatePresence>

      {/* Indicateur d'étapes */}
      {step !== 'upload' && (
        <div className="flex items-center gap-2 mb-6">
          {['Analyse', 'Findings', 'Tests'].map((label, i) => {
            const s = STEPS[i]
            const active = s === step
            const done   = STEPS.indexOf(step) > i
            return (
              <div key={s} className="flex items-center gap-2">
                <div className={[
                  'w-5 h-5 rounded-full text-xs font-semibold flex items-center justify-center transition-colors',
                  active ? 'bg-accent text-white' : done ? 'bg-low text-white' : 'bg-border text-text-3',
                ].join(' ')}>
                  {i + 1}
                </div>
                <span className={`text-xs ${active ? 'text-text font-medium' : 'text-text-3'}`}>{label}</span>
                {i < 2 && <span className="text-border mx-1">—</span>}
              </div>
            )
          })}
        </div>
      )}

      {/* Contenu de l'étape courante */}
      <AnimatePresence mode="wait">
        {step === 'upload' && (
          <motion.div key="upload" {...fadeSlide}>
            <UploadZone onAnalyzed={onAnalyzed} />
          </motion.div>
        )}

        {step === 'findings' && session && (
          <motion.div key="findings" {...fadeSlide}>
            <FindingsList session={session} onTestsGenerated={onTestsGenerated} />
          </motion.div>
        )}

        {step === 'tests' && (
          <motion.div key="tests" {...fadeSlide}>
            <TestPreview tests={tests} sessionId={session?.session_id} />
          </motion.div>
        )}
      </AnimatePresence>
    </AppShell>
  )
}
