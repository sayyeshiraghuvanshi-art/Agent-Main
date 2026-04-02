import { motion } from 'framer-motion'
import { ListFilter } from 'lucide-react'

const TASKS = [
  {
    name: 'easy_task',
    label: 'Easy',
    emoji: '🟢',
    desc: 'Classify the email by category and priority',
    maxScore: 0.30,
    actions: ['classify'],
    color: 'border-emerald-500/50 bg-emerald-500/10 text-emerald-300',
    activeColor: 'border-emerald-400 bg-emerald-500/20 shadow-[0_0_20px_rgba(16,185,129,0.15)]',
    badge: 'bg-emerald-500/20 text-emerald-400',
  },
  {
    name: 'medium_task',
    label: 'Medium',
    emoji: '🟡',
    desc: 'Classify the email, then write a professional reply',
    maxScore: 0.70,
    actions: ['classify', 'reply'],
    color: 'border-yellow-500/50 bg-yellow-500/10 text-yellow-300',
    activeColor: 'border-yellow-400 bg-yellow-500/20 shadow-[0_0_20px_rgba(234,179,8,0.15)]',
    badge: 'bg-yellow-500/20 text-yellow-400',
  },
  {
    name: 'hard_task',
    label: 'Hard',
    emoji: '🔴',
    desc: 'Full pipeline: classify → reply → schedule → escalate',
    maxScore: 1.00,
    actions: ['classify', 'reply', 'schedule', 'escalate'],
    color: 'border-red-500/50 bg-red-500/10 text-red-300',
    activeColor: 'border-red-400 bg-red-500/20 shadow-[0_0_20px_rgba(239,68,68,0.15)]',
    badge: 'bg-red-500/20 text-red-400',
  },
]

export default function TaskSelector({ selected, onChange, disabled }) {
  return (
    <div className="flex items-center gap-3">
      <div className="flex items-center gap-2">
        <ListFilter className="w-4 h-4 text-slate-500" />
        <span className="text-xs text-slate-500 font-medium whitespace-nowrap">Task:</span>
      </div>
      <div className="flex gap-2">
        {TASKS.map(task => {
          const isActive = selected === task.name
          return (
            <motion.button
              key={task.name}
              onClick={() => !disabled && onChange(task.name)}
              disabled={disabled}
              whileHover={{ scale: disabled ? 1 : 1.03 }}
              whileTap={{ scale: disabled ? 1 : 0.97 }}
              title={`${task.desc} (max score: ${task.maxScore})`}
              className={`
                flex items-center gap-1.5 px-3 py-1.5 rounded-xl border text-xs font-semibold
                transition-all duration-200
                ${isActive ? task.activeColor : 'border-slate-700 bg-slate-800/60 text-slate-400 hover:border-slate-600 hover:text-slate-300'}
                ${disabled ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}
              `}
            >
              <span>{task.emoji}</span>
              {task.label}
            </motion.button>
          )
        })}
      </div>
    </div>
  )
}
