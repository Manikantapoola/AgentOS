'use client'
import { useRef, useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { useAgentStore } from '@/store/useAgentStore'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

export default function FileUpload() {
  const fileRef = useRef<HTMLInputElement>(null)
  const [uploading, setUploading] = useState(false)
  const [error, setError] = useState('')
  const { setSession, reset, workflowStatus } = useAgentStore()

  const handleFile = async (file: File) => {
    if (!file.name.endsWith('.xlsx') && !file.name.endsWith('.csv')) {
      setError('Only .xlsx and .csv files are supported.')
      return
    }

    setUploading(true)
    setError('')
    reset()

    const formData = new FormData()
    formData.append('file', file)

    try {
      const res = await fetch(`${API_URL}/api/upload`, {
        method: 'POST',
        body: formData,
      })

      if (!res.ok) {
        const err = await res.json()
        throw new Error(err.detail ?? 'Upload failed.')
      }

      const data = await res.json()
      setSession(data.session_id, data.filename)
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : 'Upload failed.')
    } finally {
      setUploading(false)
    }
  }

  const onInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (file) handleFile(file)
    e.target.value = ''
  }

  const onDrop = (e: React.DragEvent) => {
    e.preventDefault()
    const file = e.dataTransfer.files?.[0]
    if (file) handleFile(file)
  }

  return (
    <>
      <input
        ref={fileRef}
        type="file"
        accept=".xlsx,.csv"
        className="hidden"
        onChange={onInputChange}
      />
      <motion.button
        whileHover={{ scale: 1.02 }}
        whileTap={{ scale: 0.98 }}
        onClick={() => fileRef.current?.click()}
        disabled={uploading || workflowStatus === 'running'}
        onDragOver={(e) => e.preventDefault()}
        onDrop={onDrop}
        className={`flex items-center gap-2 px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
          uploading || workflowStatus === 'running'
            ? 'bg-white/5 text-white/30 cursor-not-allowed border border-white/10'
            : 'bg-gradient-to-r from-cyan-400/20 to-purple-600/20 hover:from-cyan-400/30 hover:to-purple-600/30 text-white border border-cyan-400/30 cursor-pointer'
        }`}
      >
        {uploading ? (
          <>
            <motion.div
              animate={{ rotate: 360 }}
              transition={{ duration: 1, repeat: Infinity, ease: 'linear' }}
              className="w-3 h-3 border border-white/30 border-t-white/80 rounded-full"
            />
            <span>Uploading...</span>
          </>
        ) : (
          <>
            <span>📂</span>
            <span>Upload File</span>
          </>
        )}
      </motion.button>

      <AnimatePresence>
        {error && (
          <motion.div
            initial={{ opacity: 0, y: -8 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0 }}
            className="absolute top-16 right-4 bg-red-500/20 border border-red-500/30 text-red-300 text-xs px-3 py-2 rounded-lg z-50"
          >
            {error}
            <button onClick={() => setError('')} className="ml-2 text-red-300/50 hover:text-red-300">✕</button>
          </motion.div>
        )}
      </AnimatePresence>
    </>
  )
}
