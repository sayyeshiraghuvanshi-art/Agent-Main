import { motion, AnimatePresence } from 'framer-motion'
import { Bot, Play, ChevronDown, ChevronUp, Trophy, Zap } from 'lucide-react'
import { useState } from 'react'

export default function AgentRunner({ onRun, loading, result, task }) {
  const [expanded, setExpanded] = useState(false)

  const score = result?.grade?.score
  const maxScore = result?.grade?.max_score
  const pct = score != null ? (score / (maxScore || 1)) * 100 : 0

  const scoreColor = pct >= 70 ? 'text-emerald-400' : pct >= 40 ? 'text-blue-400' : 'text-yellow-400'

  return (
    <motion.button
      onClick={onRun}
      disabled={loading}
      whileHover={{ scale: loading ? 1 : 1.02 }}
      whileTap={{ scale: loading ? 1 : 0.98 }}
      className={`
        flex items-center gap-2.5 px-4 py-2 rounded-xl border font-semibold text-sm
        transition-all duration-200
        ${loading
          ? 'bg-violet-500/10 border-violet-500/30 text-violet-500 cursor-wait'
          : 'bg-gradient-to-r from-violet-600/20 to-blue-600/20 border-violet-500/40 text-violet-300 hover:from-violet-600/30 hover:to-blue-600/30 hover:border-violet-400/60'
        }
      `}
    >
      {loading ? (
        <>
          <div className="spinner w-4 h-4" style={{ borderTopColor: '#a78bfa' }} />
          Running AI...
        </>
      ) : (
        <>
          <Bot className="w-4 h-4" />
          Run AI Agent
        </>
      )}
    </motion.button>
  )
}
