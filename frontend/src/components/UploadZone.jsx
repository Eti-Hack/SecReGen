import { useRef, useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Upload, AlertCircle } from 'lucide-react'
import { api } from '../lib/api'

export default function UploadZone({ onAnalyzed }) {
  const [dragging, setDragging] = useState(false)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const inputRef = useRef()

  async function handleFile(file) {
    if (!file.name.endsWith('.apk')) {
      setError("Le fichier doit avoir l'extension .apk")
      return
    }
    setLoading(true)
    setError(null)
    try {
      const result = await api.analyzeApk(file)
      onAnalyzed(result)
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  function onDrop(e) {
    e.preventDefault()
    setDragging(false)
    const file = e.dataTransfer.files[0]
    if (file) handleFile(file)
  }

  return (
    <div className="flex flex-col items-center justify-center min-h-[60vh] gap-6">
      <div className="text-center mb-2">
        <h1 className="font-display text-3xl font-semibold text-text">Analyse de sécurité APK</h1>
        <p className="text-text-3 mt-2 text-sm">Déposez votre APK Android pour détecter les vulnérabilités et générer des tests de régression</p>
      </div>

      <motion.div
        animate={{ borderColor: dragging ? 'var(--color-accent)' : 'var(--color-border)' }}
        transition={{ duration: 0.15 }}
        onDragOver={(e) => { e.preventDefault(); setDragging(true) }}
        onDragLeave={() => setDragging(false)}
        onDrop={onDrop}
        onClick={() => !loading && inputRef.current?.click()}
        className="w-full max-w-lg border-2 border-dashed rounded-xl p-14 flex flex-col items-center gap-5 cursor-pointer select-none"
      >
        <input
          ref={inputRef}
          type="file"
          accept=".apk"
          className="hidden"
          onChange={(e) => e.target.files[0] && handleFile(e.target.files[0])}
        />

        <AnimatePresence mode="wait">
          {loading ? (
            <motion.div
              key="loading"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="flex flex-col items-center gap-3"
            >
              <span className="w-8 h-8 border-2 border-accent border-t-transparent rounded-full animate-spin" />
              <p className="text-sm text-text-3">Analyse androguard en cours…</p>
            </motion.div>
          ) : (
            <motion.div
              key="idle"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="flex flex-col items-center gap-3"
            >
              <motion.div
                animate={{ y: dragging ? -4 : 0 }}
                transition={{ duration: 0.2 }}
              >
                <Upload size={36} strokeWidth={1.75} className="text-text-3" />
              </motion.div>
              <div className="text-center">
                <p className="font-medium text-text">Déposer un APK ici</p>
                <p className="text-sm text-text-3 mt-1">ou cliquer pour parcourir</p>
              </div>
              <p className="text-xs text-text-3 border border-border rounded px-2 py-0.5">max 100 Mo</p>
            </motion.div>
          )}
        </AnimatePresence>
      </motion.div>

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
    </div>
  )
}
