import { motion, AnimatePresence } from 'framer-motion'
import { Terminal, Trash2, Tag, MessageSquare, Calendar, AlertOctagon, Archive, ShieldOff, Activity } from 'lucide-react'
import { useRef, useEffect } from 'react'

const ACTION_ICONS = {
  classify:  { icon: Tag,          color: 'text-blue-400',    bg: 'bg-blue-500/10 border-blue-500/20' },
  reply:     { icon: MessageSquare, color: 'text-emerald-400', bg: 'bg-emerald-500/10 border-emerald-500/20' },
  schedule:  { icon: Calendar,     color: 'text-violet-400',  bg: 'bg-violet-500/10 border-violet-500/20' },
  escalate:  { icon: AlertOctagon, color: 'text-orange-400',  bg: 'bg-orange-500/10 border-orange-500/20' },
  archive:   { icon: Archive,      color: 'text-slate-400',   bg: 'bg-slate-500/10 border-slate-500/20' },
  mark_spam: { icon: ShieldOff,    color: 'text-red-400',     bg: 'bg-red-500/10 border-red-500/20' },
}

function LogEntry({ entry, index }) {
  const typeKey = entry.action_type?.toLowerCase().replace('actiontype.', '')
  const meta = ACTION_ICONS[typeKey] || { icon: Activity, color: 'text-slate-400', bg: 'bg-slate-500/10 border-slate-500/20' }
  const Icon = meta.icon
  const isPositive = (entry.reward ?? 0) >= 0

  return (
    <motion.div
      className={`log-entry flex items-start gap-3 p-3 rounded-xl border ${meta.bg}`}
      initial={{ opacity: 0, x: -10 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ duration: 0.2 }}
    >
      {/* Step number */}
      <div className="flex-shrink-0 w-6 h-6 rounded-md bg-slate-800 flex items-center justify-center">
        <span className="text-slate-500 text-xs font-mono font-bold">{entry.step ?? index + 1}</span>
      </div>

      {/* Icon */}
      <div className={`flex-shrink-0 w-7 h-7 rounded-lg bg-slate-800/80 flex items-center justify-center`}>
        <Icon className={`w-3.5 h-3.5 ${meta.color}`} />
      </div>

      {/* Content */}
      <div className="flex-1 min-w-0">
        <div className="flex items-center justify-between gap-2 mb-0.5">
          <span className={`text-xs font-semibold ${meta.color} uppercase tracking-wide`}>
            {typeKey || entry.action_type}
          </span>
          <span className={`text-xs font-mono font-bold ${isPositive ? 'text-emerald-400' : 'text-red-400'}`}>
            {isPositive ? '+' : ''}{(entry.reward ?? 0).toFixed(4)}
          </span>
        </div>
        <p className="text-slate-400 text-xs truncate font-mono leading-relaxed">
          {entry.content || entry.action_content || '—'}
        </p>
        {entry.cumulative_reward != null && (
          <p className="text-slate-600 text-xs mt-0.5">
            Cumulative: <span className="text-slate-500 font-mono">{entry.cumulative_reward.toFixed(4)}</span>
          </p>
        )}
      </div>
    </motion.div>
  )
}

export default function LogPanel({ logs, onClear }) {
  const bottomRef = useRef(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [logs])

  return (
    <motion.div
      className="glass-card flex flex-col gap-0 overflow-hidden"
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3, delay: 0.15 }}
    >
      {/* Header */}
      <div className="flex items-center justify-between px-5 py-4 border-b border-slate-800/60">
        <div className="flex items-center gap-2">
          <Terminal className="w-4 h-4 text-emerald-400" />
          <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">
            Episode Log
          </span>
          {logs.length > 0 && (
            <span className="text-xs bg-slate-800 text-slate-500 px-2 py-0.5 rounded-full">
              {logs.length}
            </span>
          )}
        </div>
        {logs.length > 0 && (
          <button
            onClick={onClear}
            className="flex items-center gap-1.5 text-xs text-slate-600 hover:text-red-400 transition-colors"
          >
            <Trash2 className="w-3.5 h-3.5" />
            Clear
          </button>
        )}
      </div>

      {/* Entries */}
      <div className="flex-1 overflow-y-auto p-4 max-h-52 space-y-2">
        <AnimatePresence>
          {logs.length === 0 ? (
            <div className="flex flex-col items-center justify-center py-8 gap-2">
              <Terminal className="w-8 h-8 text-slate-700" />
              <p className="text-slate-600 text-xs">No actions yet</p>
            </div>
          ) : (
            logs.map((entry, i) => <LogEntry key={`${entry.step}-${i}`} entry={entry} index={i} />)
          )}
        </AnimatePresence>
        <div ref={bottomRef} />
      </div>
    </motion.div>
  )
}
