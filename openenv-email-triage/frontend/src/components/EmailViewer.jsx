import { motion } from 'framer-motion'
import { Mail, Clock, User, ChevronDown, ChevronUp, Tag, AlertTriangle } from 'lucide-react'
import { useState } from 'react'

const CATEGORY_COLORS = {
  spam:               'bg-red-500/20 text-red-400 border-red-500/30',
  meeting:            'bg-blue-500/20 text-blue-400 border-blue-500/30',
  bug_report:         'bg-orange-500/20 text-orange-400 border-orange-500/30',
  customer_complaint: 'bg-yellow-500/20 text-yellow-400 border-yellow-500/30',
  hr:                 'bg-purple-500/20 text-purple-400 border-purple-500/30',
  production_issue:   'bg-red-600/20 text-red-300 border-red-600/30',
  marketing:          'bg-pink-500/20 text-pink-400 border-pink-500/30',
  general:            'bg-slate-500/20 text-slate-400 border-slate-500/30',
}

const PRIORITY_STYLES = {
  critical: 'bg-red-500/20 text-red-400 border border-red-500/50 badge-critical',
  high:     'bg-orange-500/20 text-orange-400 border border-orange-500/50 badge-high',
  medium:   'bg-yellow-500/20 text-yellow-400 border border-yellow-500/50',
  low:      'bg-slate-500/20 text-slate-400 border border-slate-500/30',
}

function Avatar({ sender }) {
  const initials = sender
    ? sender.replace(/<.*>/, '').trim().split(' ')
        .map(w => w[0]).join('').slice(0, 2).toUpperCase()
    : '??'
  const colors = ['from-blue-500 to-violet-500', 'from-emerald-500 to-teal-500',
    'from-orange-500 to-red-500', 'from-pink-500 to-rose-500']
  const color = colors[sender?.charCodeAt(0) % colors.length] || colors[0]
  return (
    <div className={`w-10 h-10 rounded-full bg-gradient-to-br ${color} flex items-center justify-center text-white font-bold text-sm flex-shrink-0`}>
      {initials}
    </div>
  )
}

export default function EmailViewer({ observation }) {
  const [historyOpen, setHistoryOpen] = useState(false)

  if (!observation) {
    return (
      <div className="glass-card h-full flex flex-col items-center justify-center gap-4 p-8 text-center min-h-[400px]">
        <div className="w-16 h-16 rounded-full bg-blue-500/10 flex items-center justify-center">
          <Mail className="w-8 h-8 text-blue-400/50" />
        </div>
        <p className="text-slate-500 text-sm">No email loaded</p>
        <p className="text-slate-600 text-xs">Select a task and click Reset to start</p>
      </div>
    )
  }

  const { email, category, priority, step_number, max_steps, thread_id, history = [] } = observation

  return (
    <motion.div
      className="glass-card flex flex-col gap-0 overflow-hidden h-full"
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
    >
      {/* Header */}
      <div className="px-5 py-4 border-b border-slate-800/60">
        <div className="flex items-center justify-between mb-1">
          <div className="flex items-center gap-2">
            <Mail className="w-4 h-4 text-blue-400" />
            <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Inbox</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="text-xs text-slate-500 font-mono">
              Step {step_number + 1}/{max_steps}
            </span>
          </div>
        </div>
        {/* Badges row */}
        <div className="flex flex-wrap gap-2 mt-2">
          {category && (
            <span className={`text-xs px-2.5 py-0.5 rounded-full border font-medium ${CATEGORY_COLORS[category] || CATEGORY_COLORS.general}`}>
              <Tag className="w-3 h-3 inline mr-1" />
              {category.replace('_', ' ')}
            </span>
          )}
          {priority && (
            <span className={`text-xs px-2.5 py-0.5 rounded-full font-medium ${PRIORITY_STYLES[priority] || PRIORITY_STYLES.low}`}>
              {priority === 'critical' && <AlertTriangle className="w-3 h-3 inline mr-1" />}
              {priority}
            </span>
          )}
        </div>
      </div>

      {/* Email card */}
      <div className="flex-1 overflow-y-auto">
        <div className="p-5">
          {/* Sender + time row */}
          <div className="flex items-start gap-3 mb-4">
            <Avatar sender={email?.sender} />
            <div className="flex-1 min-w-0">
              <p className="text-slate-200 font-semibold text-sm truncate">
                {email?.sender?.replace(/<.*>/, '').trim() || 'Unknown Sender'}
              </p>
              <p className="text-slate-500 text-xs truncate">
                {email?.sender?.match(/<(.+)>/)?.[1] || email?.sender}
              </p>
              <div className="flex items-center gap-1 mt-0.5">
                <Clock className="w-3 h-3 text-slate-600" />
                <span className="text-slate-600 text-xs font-mono">
                  {email?.timestamp ? new Date(email.timestamp).toLocaleString() : '-'}
                </span>
              </div>
            </div>
          </div>

          {/* Subject */}
          <div className="mb-4">
            <h3 className="text-slate-100 font-bold text-base leading-snug">
              {email?.subject || '(No Subject)'}
            </h3>
          </div>

          {/* Body */}
          <div className="bg-slate-800/30 rounded-xl p-4 border border-slate-700/30">
            <pre className="text-slate-300 text-sm leading-relaxed whitespace-pre-wrap font-sans">
              {email?.body || '(Empty body)'}
            </pre>
          </div>

          {/* Thread ID */}
          <div className="mt-3 flex items-center gap-2">
            <span className="text-slate-600 text-xs">Thread:</span>
            <span className="text-slate-600 text-xs font-mono truncate">{thread_id}</span>
          </div>

          {/* Thread history */}
          {history && history.length > 0 && (
            <div className="mt-4">
              <button
                onClick={() => setHistoryOpen(o => !o)}
                className="flex items-center gap-2 text-blue-400 text-sm hover:text-blue-300 transition-colors w-full"
              >
                {historyOpen ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
                Thread History ({history.length} message{history.length !== 1 ? 's' : ''})
              </button>
              <motion.div
                initial={false}
                animate={{ height: historyOpen ? 'auto' : 0, opacity: historyOpen ? 1 : 0 }}
                transition={{ duration: 0.2 }}
                className="overflow-hidden"
              >
                {history.map((msg, i) => (
                  <div key={i} className="mt-3 pl-3 border-l-2 border-slate-700">
                    <div className="flex items-center gap-2 mb-1">
                      <User className="w-3 h-3 text-slate-500" />
                      <span className="text-slate-400 text-xs font-medium">{msg.sender}</span>
                    </div>
                    <p className="text-slate-500 text-xs font-semibold">{msg.subject}</p>
                    <p className="text-slate-600 text-xs mt-1 leading-relaxed line-clamp-3">{msg.body}</p>
                  </div>
                ))}
              </motion.div>
            </div>
          )}
        </div>
      </div>
    </motion.div>
  )
}
