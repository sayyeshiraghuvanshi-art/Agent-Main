import { motion } from 'framer-motion'
import { useState } from 'react'
import {
  Tag, MessageSquare, Calendar, AlertOctagon,
  Archive, ShieldOff, Send, ChevronRight
} from 'lucide-react'

const ACTIONS = [
  {
    type: 'classify',
    label: 'Classify',
    icon: Tag,
    color: 'blue',
    placeholder: 'e.g. spam:low  or  meeting:medium',
    hint: 'Format: category:priority',
    suggestions: ['spam:low', 'meeting:medium', 'bug_report:high', 'production_issue:critical', 'customer_complaint:high', 'hr:medium', 'marketing:low', 'general:medium'],
  },
  {
    type: 'reply',
    label: 'Reply',
    icon: MessageSquare,
    color: 'emerald',
    placeholder: 'Write a professional reply...',
    hint: 'Compose a clear, professional email reply',
    suggestions: [],
  },
  {
    type: 'schedule',
    label: 'Schedule',
    icon: Calendar,
    color: 'violet',
    placeholder: 'e.g. 2025-04-02T10:00:00',
    hint: 'ISO-8601 datetime for follow-up',
    suggestions: [],
  },
  {
    type: 'escalate',
    label: 'Escalate',
    icon: AlertOctagon,
    color: 'orange',
    placeholder: 'Reason for escalation...',
    hint: 'Explain why human review is needed',
    suggestions: [],
  },
  {
    type: 'archive',
    label: 'Archive',
    icon: Archive,
    color: 'slate',
    placeholder: 'Optional note...',
    hint: 'Archive this email thread',
    suggestions: [],
  },
  {
    type: 'mark_spam',
    label: 'Spam',
    icon: ShieldOff,
    color: 'red',
    placeholder: 'Optional reason...',
    hint: 'Mark as spam',
    suggestions: [],
  },
]

const COLOR_CLASSES = {
  blue:    { btn: 'border-blue-500/40 text-blue-400 bg-blue-500/10 hover:bg-blue-500/20',    active: 'border-blue-500 text-blue-300 bg-blue-500/25 shadow-[0_0_15px_rgba(59,130,246,0.2)]' },
  emerald: { btn: 'border-emerald-500/40 text-emerald-400 bg-emerald-500/10 hover:bg-emerald-500/20', active: 'border-emerald-500 text-emerald-300 bg-emerald-500/25 shadow-[0_0_15px_rgba(16,185,129,0.2)]' },
  violet:  { btn: 'border-violet-500/40 text-violet-400 bg-violet-500/10 hover:bg-violet-500/20',  active: 'border-violet-500 text-violet-300 bg-violet-500/25 shadow-[0_0_15px_rgba(139,92,246,0.2)]' },
  orange:  { btn: 'border-orange-500/40 text-orange-400 bg-orange-500/10 hover:bg-orange-500/20', active: 'border-orange-500 text-orange-300 bg-orange-500/25 shadow-[0_0_15px_rgba(249,115,22,0.2)]' },
  slate:   { btn: 'border-slate-600/40 text-slate-400 bg-slate-600/10 hover:bg-slate-600/20',    active: 'border-slate-400 text-slate-200 bg-slate-600/25 shadow-[0_0_15px_rgba(100,116,139,0.2)]' },
  red:     { btn: 'border-red-500/40 text-red-400 bg-red-500/10 hover:bg-red-500/20',          active: 'border-red-500 text-red-300 bg-red-500/25 shadow-[0_0_15px_rgba(239,68,68,0.2)]' },
}

export default function ActionPanel({ observation, onStep, loading, done }) {
  const [selectedAction, setSelectedAction] = useState('classify')
  const [content, setContent] = useState('')
  const [showSuggestions, setShowSuggestions] = useState(false)

  const active = ACTIONS.find(a => a.type === selectedAction)

  const handleSelect = (type) => {
    setSelectedAction(type)
    setContent('')
    setShowSuggestions(false)
  }

  const handleSubmit = () => {
    if (!content.trim() && !['archive'].includes(selectedAction)) return
    onStep(selectedAction, content)
    setContent('')
  }

  const disabled = !observation || loading || done

  return (
    <motion.div
      className="glass-card flex flex-col gap-0 overflow-hidden h-full"
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3, delay: 0.05 }}
    >
      {/* Header */}
      <div className="px-5 py-4 border-b border-slate-800/60">
        <div className="flex items-center gap-2">
          <Send className="w-4 h-4 text-violet-400" />
          <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Action Panel</span>
        </div>
        {done && (
          <div className="mt-2 text-xs text-emerald-400 bg-emerald-500/10 border border-emerald-500/20 rounded-lg px-3 py-2">
            ✅ Episode complete — reset to start a new one
          </div>
        )}
      </div>

      <div className="flex-1 flex flex-col gap-5 p-5 overflow-y-auto">
        {/* Action buttons grid */}
        <div>
          <p className="text-xs text-slate-500 mb-3 font-medium uppercase tracking-wider">Select Action</p>
          <div className="grid grid-cols-3 gap-2">
            {ACTIONS.map(({ type, label, icon: Icon, color }) => {
              const styles = COLOR_CLASSES[color]
              const isActive = selectedAction === type
              return (
                <motion.button
                  key={type}
                  onClick={() => handleSelect(type)}
                  disabled={disabled}
                  whileHover={{ scale: disabled ? 1 : 1.03 }}
                  whileTap={{ scale: disabled ? 1 : 0.97 }}
                  className={`
                    flex flex-col items-center gap-1.5 py-3 px-2 rounded-xl border
                    text-xs font-medium transition-all duration-200
                    ${isActive ? styles.active : styles.btn}
                    ${disabled ? 'opacity-40 cursor-not-allowed' : 'cursor-pointer'}
                  `}
                >
                  <Icon className="w-4 h-4" />
                  {label}
                </motion.button>
              )
            })}
          </div>
        </div>

        {/* Content input */}
        <div className="flex-1 flex flex-col gap-2">
          <div className="flex items-center justify-between">
            <p className="text-xs text-slate-500 font-medium uppercase tracking-wider">Content</p>
            <span className="text-xs text-slate-600">{active?.hint}</span>
          </div>

          {/* Suggestions for classify */}
          {active?.suggestions?.length > 0 && (
            <div>
              <button
                onClick={() => setShowSuggestions(s => !s)}
                className="text-xs text-blue-400 hover:text-blue-300 mb-2 flex items-center gap-1"
              >
                <ChevronRight className={`w-3 h-3 transition-transform ${showSuggestions ? 'rotate-90' : ''}`} />
                Quick suggestions
              </button>
              {showSuggestions && (
                <motion.div
                  initial={{ opacity: 0, height: 0 }}
                  animate={{ opacity: 1, height: 'auto' }}
                  className="flex flex-wrap gap-1.5 mb-3"
                >
                  {active.suggestions.map(s => (
                    <button
                      key={s}
                      onClick={() => setContent(s)}
                      className="text-xs px-2.5 py-1 rounded-lg bg-slate-800 border border-slate-700 text-slate-300 hover:border-blue-500/50 hover:text-blue-400 transition-all"
                    >
                      {s}
                    </button>
                  ))}
                </motion.div>
              )}
            </div>
          )}

          <textarea
            value={content}
            onChange={e => setContent(e.target.value)}
            placeholder={active?.placeholder || 'Enter content...'}
            disabled={disabled}
            rows={selectedAction === 'reply' ? 6 : 3}
            className="w-full bg-slate-800/60 border border-slate-700/60 rounded-xl px-4 py-3 text-sm
              text-slate-200 placeholder-slate-600 resize-none
              focus:outline-none focus:border-blue-500/60 focus:ring-1 focus:ring-blue-500/30
              disabled:opacity-40 disabled:cursor-not-allowed
              transition-colors duration-200 font-mono leading-relaxed"
          />
        </div>

        {/* Submit button */}
        <motion.button
          onClick={handleSubmit}
          disabled={disabled || (!content.trim() && selectedAction !== 'archive')}
          whileHover={{ scale: disabled ? 1 : 1.02 }}
          whileTap={{ scale: disabled ? 1 : 0.98 }}
          className={`
            flex items-center justify-center gap-2.5 py-3 px-6 rounded-xl
            font-semibold text-sm transition-all duration-200 w-full
            ${disabled || (!content.trim() && selectedAction !== 'archive')
              ? 'bg-slate-800 text-slate-600 cursor-not-allowed border border-slate-700'
              : 'bg-gradient-to-r from-blue-600 to-violet-600 text-white hover:from-blue-500 hover:to-violet-500 shadow-lg shadow-blue-500/20 border border-blue-500/30'
            }
          `}
        >
          {loading ? (
            <><div className="spinner w-4 h-4" /> Submitting...</>
          ) : (
            <><Send className="w-4 h-4" /> Submit Action</>
          )}
        </motion.button>
      </div>
    </motion.div>
  )
}
