import { motion } from 'framer-motion'
import { RotateCcw, ChevronRight, Zap } from 'lucide-react'

export default function StepControls({ onReset, loading, observation, seed, onSeedChange }) {
  return (
    <div className="flex items-center gap-3 flex-wrap">
      {/* Seed input */}
      <div className="flex items-center gap-2">
        <span className="text-xs text-slate-500 font-medium whitespace-nowrap">Seed:</span>
        <input
          type="number"
          value={seed}
          onChange={e => onSeedChange(e.target.value)}
          className="w-20 bg-slate-800/60 border border-slate-700 rounded-lg px-2.5 py-1.5 text-xs text-slate-300 font-mono
            focus:outline-none focus:border-blue-500/60 focus:ring-1 focus:ring-blue-500/20 transition-colors"
          placeholder="42"
        />
      </div>

      {/* Reset button */}
      <motion.button
        onClick={onReset}
        disabled={loading}
        whileHover={{ scale: loading ? 1 : 1.03 }}
        whileTap={{ scale: loading ? 1 : 0.97 }}
        className={`
          flex items-center gap-2 px-4 py-2 rounded-xl border font-semibold text-sm
          transition-all duration-200
          ${loading
            ? 'bg-blue-500/10 border-blue-500/30 text-blue-500 cursor-wait'
            : 'bg-gradient-to-r from-blue-600/20 to-cyan-600/20 border-blue-500/40 text-blue-300 hover:from-blue-600/30 hover:to-cyan-600/30 hover:border-blue-400/60'
          }
        `}
      >
        {loading ? (
          <><div className="spinner w-4 h-4" /> Resetting...</>
        ) : (
          <><RotateCcw className="w-4 h-4" /> Reset</>
        )}
      </motion.button>
    </div>
  )
}
