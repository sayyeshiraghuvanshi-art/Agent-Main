import { motion, AnimatePresence } from 'framer-motion'
import { TrendingUp, CheckCircle, Circle, Award } from 'lucide-react'

const SCORE_COLOR = (score) => {
  if (score >= 0.7) return { bar: 'from-emerald-500 to-teal-400', text: 'text-emerald-400', glow: 'shadow-[0_0_20px_rgba(16,185,129,0.3)]' }
  if (score >= 0.4) return { bar: 'from-blue-500 to-violet-500',  text: 'text-blue-400',    glow: 'shadow-[0_0_20px_rgba(59,130,246,0.3)]' }
  if (score >= 0.2) return { bar: 'from-yellow-500 to-orange-400', text: 'text-yellow-400',  glow: 'shadow-[0_0_20px_rgba(234,179,8,0.3)]' }
  return               { bar: 'from-slate-600 to-slate-500',       text: 'text-slate-400',   glow: '' }
}

function CircleProgress({ value, max = 1 }) {
  const pct = Math.min(1, value / max)
  const r = 36
  const circ = 2 * Math.PI * r
  const offset = circ * (1 - pct)
  const colors = SCORE_COLOR(pct)

  return (
    <div className="relative w-24 h-24 flex items-center justify-center">
      <svg className="w-24 h-24 -rotate-90" viewBox="0 0 80 80">
        <circle cx="40" cy="40" r={r} fill="none" stroke="rgba(30,41,59,0.8)" strokeWidth="6" />
        <motion.circle
          cx="40" cy="40" r={r}
          fill="none"
          stroke="url(#rewardGrad)"
          strokeWidth="6"
          strokeLinecap="round"
          strokeDasharray={circ}
          initial={{ strokeDashoffset: circ }}
          animate={{ strokeDashoffset: offset }}
          transition={{ duration: 0.8, ease: 'easeOut' }}
        />
        <defs>
          <linearGradient id="rewardGrad" x1="0%" y1="0%" x2="100%" y2="0%">
            <stop offset="0%" stopColor="#3b82f6" />
            <stop offset="100%" stopColor="#a78bfa" />
          </linearGradient>
        </defs>
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center">
        <span className={`text-xl font-bold ${colors.text}`}>{(pct * 100).toFixed(0)}%</span>
      </div>
    </div>
  )
}

export default function RewardPanel({ reward, cumulative, done, step, maxSteps, gradeResult }) {
  const displayScore = cumulative ?? 0
  const colors = SCORE_COLOR(displayScore)

  const components = reward?.components || reward?.breakdown || null

  return (
    <motion.div
      className="glass-card p-5 flex flex-col gap-4"
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3, delay: 0.1 }}
    >
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <TrendingUp className="w-4 h-4 text-blue-400" />
          <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Reward</span>
        </div>
        <AnimatePresence>
          {done && (
            <motion.div
              initial={{ opacity: 0, scale: 0.8 }}
              animate={{ opacity: 1, scale: 1 }}
              className="flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-emerald-500/15 border border-emerald-500/30"
            >
              <CheckCircle className="w-3.5 h-3.5 text-emerald-400" />
              <span className="text-emerald-400 text-xs font-semibold">Done</span>
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      {/* Main score row */}
      <div className="flex items-center justify-between gap-4">
        <CircleProgress value={displayScore} max={1} />

        <div className="flex-1 space-y-3">
          {/* Cumulative reward */}
          <div>
            <div className="flex items-center justify-between mb-1.5">
              <span className="text-xs text-slate-500">Cumulative</span>
              <span className={`text-sm font-bold font-mono ${colors.text}`}>
                {displayScore.toFixed(4)}
              </span>
            </div>
            <div className="h-2 bg-slate-800 rounded-full overflow-hidden">
              <motion.div
                className={`h-full rounded-full bg-gradient-to-r ${colors.bar}`}
                initial={{ width: '0%' }}
                animate={{ width: `${Math.max(0, displayScore * 100)}%` }}
                transition={{ duration: 0.6, ease: 'easeOut' }}
                style={{ boxShadow: displayScore > 0 ? '0 0 8px rgba(59,130,246,0.4)' : 'none' }}
              />
            </div>
          </div>

          {/* Last reward */}
          {reward && (
            <div>
              <div className="flex items-center justify-between mb-1.5">
                <span className="text-xs text-slate-500">Last Step</span>
                <span className={`text-sm font-bold font-mono ${reward.total >= 0 ? 'text-emerald-400' : 'text-red-400'}`}>
                  {reward.total >= 0 ? '+' : ''}{reward.total?.toFixed(4)}
                </span>
              </div>
              {reward.reason && (
                <p className="text-xs text-slate-600 truncate">{reward.reason}</p>
              )}
            </div>
          )}

          {/* Steps */}
          <div className="flex items-center gap-2">
            <div className="flex gap-1">
              {Array.from({ length: Math.min(maxSteps || 10, 10) }).map((_, i) => (
                <div
                  key={i}
                  className={`w-2 h-2 rounded-full transition-colors ${
                    i < step ? 'bg-blue-500' : 'bg-slate-700'
                  }`}
                />
              ))}
            </div>
            <span className="text-xs text-slate-500">{step}/{maxSteps || 10} steps</span>
          </div>
        </div>
      </div>

      {/* Grade result (after baseline run) */}
      <AnimatePresence>
        {gradeResult && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            className="border-t border-slate-800/60 pt-4"
          >
            <div className="flex items-center gap-2 mb-3">
              <Award className="w-4 h-4 text-yellow-400" />
              <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Grade</span>
            </div>
            <div className="flex items-center justify-between p-3 bg-slate-800/40 rounded-xl border border-slate-700/40">
              <span className="text-slate-400 text-sm">Final Score</span>
              <span className="text-yellow-400 font-bold text-lg font-mono">
                {gradeResult.score?.toFixed(2)} / {gradeResult.max_score?.toFixed(2)}
              </span>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  )
}
