import { useState, useCallback, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Inbox, Sun, Moon, Wifi, WifiOff, Github, Sparkles } from 'lucide-react'
import EmailViewer from './components/EmailViewer'
import ActionPanel from './components/ActionPanel'
import RewardPanel from './components/RewardPanel'
import TaskSelector from './components/TaskSelector'
import AgentRunner from './components/AgentRunner'
import LogPanel from './components/LogPanel'
import StepControls from './components/StepControls'
import { resetEnv, stepEnv, runBaseline, gradeEpisode, checkAIHealth } from './api/client'

// Toast component
function Toast({ toast }) {
  return (
    <AnimatePresence>
      {toast && (
        <motion.div
          initial={{ opacity: 0, y: 20, scale: 0.9 }}
          animate={{ opacity: 1, y: 0, scale: 1 }}
          exit={{ opacity: 0, y: 20, scale: 0.9 }}
          transition={{ type: 'spring', stiffness: 400, damping: 30 }}
          className={`toast ${toast.type === 'error' ? 'toast-error' : 'toast-success'}`}
        >
          <span>{toast.type === 'error' ? '⚠️' : '✅'}</span>
          {toast.message}
        </motion.div>
      )}
    </AnimatePresence>
  )
}

// Agent result card
function AgentResultCard({ result, onClose }) {
  if (!result) return null
  const { grade, steps, task_name, total_steps } = result
  const pct = grade ? ((grade.score / grade.max_score) * 100).toFixed(1) : 0
  const scoreColor = pct >= 70 ? 'text-emerald-400' : pct >= 40 ? 'text-blue-400' : 'text-yellow-400'

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      exit={{ opacity: 0, scale: 0.95 }}
      className="glass-card p-5 border border-violet-500/30 glow-blue"
    >
      <div className="flex items-start justify-between mb-4">
        <div>
          <p className="text-xs text-slate-500 font-medium uppercase tracking-wider mb-1">AI Agent Result</p>
          <p className="text-slate-300 text-sm font-semibold">{task_name} · {total_steps} steps</p>
        </div>
        <div className="text-right">
          <p className={`text-2xl font-bold font-mono ${scoreColor}`}>
            {grade?.score?.toFixed(2)}
            <span className="text-slate-600 text-sm">/{grade?.max_score?.toFixed(2)}</span>
          </p>
          <p className="text-xs text-slate-500">{pct}% score</p>
        </div>
      </div>
      {/* Steps summary */}
      <div className="space-y-1.5 max-h-32 overflow-y-auto">
        {steps?.map((s, i) => (
          <div key={i} className="flex items-center justify-between text-xs px-2 py-1 rounded-lg bg-slate-800/40">
            <span className="text-slate-400 font-mono">Step {s.step}: <span className="text-violet-400">{String(s.action_type).replace('ActionType.', '')}</span></span>
            <span className={`font-mono font-bold ${s.reward >= 0 ? 'text-emerald-400' : 'text-red-400'}`}>
              {s.reward >= 0 ? '+' : ''}{s.reward?.toFixed(4)}
            </span>
          </div>
        ))}
      </div>
      <button onClick={onClose} className="mt-3 text-xs text-slate-600 hover:text-slate-400 transition-colors">
        Dismiss
      </button>
    </motion.div>
  )
}

export default function App() {
  const [darkMode, setDarkMode] = useState(true)
  const [task, setTask] = useState('easy_task')
  const [seed, setSeed] = useState('42')
  const [observation, setObservation] = useState(null)
  const [reward, setReward] = useState(null)
  const [cumulative, setCumulative] = useState(0)
  const [done, setDone] = useState(false)
  const [step, setStep] = useState(0)
  const [maxSteps, setMaxSteps] = useState(10)
  const [logs, setLogs] = useState([])
  const [loading, setLoading] = useState(false)
  const [agentLoading, setAgentLoading] = useState(false)
  const [agentResult, setAgentResult] = useState(null)
  const [gradeResult, setGradeResult] = useState(null)
  const [toast, setToast] = useState(null)
  const [aiStatus, setAiStatus] = useState(null) // 'ok' | 'error' | null
  const [grading, setGrading] = useState(false)

  // Apply dark mode class
  useEffect(() => {
    document.documentElement.classList.toggle('dark', darkMode)
  }, [darkMode])

  // Check AI health on mount
  useEffect(() => {
    checkAIHealth()
      .then(() => setAiStatus('ok'))
      .catch(() => setAiStatus('error'))
  }, [])

  const showToast = useCallback((message, type = 'error') => {
    setToast({ message, type })
    setTimeout(() => setToast(null), 4000)
  }, [])

  const handleReset = useCallback(async () => {
    setLoading(true)
    try {
      const data = await resetEnv(task, seed || null)
      setObservation(data.observation)
      setReward(null)
      setCumulative(0)
      setDone(false)
      setStep(0)
      setMaxSteps(data.observation?.max_steps || 10)
      setLogs([])
      setAgentResult(null)
      setGradeResult(null)
      showToast(`Episode started: ${task}`, 'success')
    } catch (err) {
      showToast(`Reset failed: ${err.message}`)
    } finally {
      setLoading(false)
    }
  }, [task, seed, showToast])

  const handleStep = useCallback(async (actionType, content) => {
    if (!observation || done) return
    setLoading(true)
    try {
      const data = await stepEnv(actionType, content)
      setObservation(data.observation)
      setReward(data.reward)
      setCumulative(data.info?.cumulative_reward ?? 0)
      setDone(data.done)
      setStep(data.info?.step ?? step + 1)
      setLogs(prev => [...prev, {
        step: data.info?.step,
        action_type: actionType,
        content: content.slice(0, 80),
        reward: data.reward?.total,
        reward_reason: data.reward?.reason,
        cumulative_reward: data.info?.cumulative_reward,
      }])
    } catch (err) {
      showToast(`Step failed: ${err.message}`)
    } finally {
      setLoading(false)
    }
  }, [observation, done, step, showToast])

  const handleRunAgent = useCallback(async () => {
    setAgentLoading(true)
    setAgentResult(null)
    try {
      const data = await resetEnv(task, seed || null)
      setObservation(data.observation)
      setReward(null)
      setCumulative(0)
      setDone(false)
      setStep(0)
      setLogs([])

      const result = await runBaseline(task, seed || null)
      setAgentResult(result)

      // Update UI with final state
      if (result.steps?.length > 0) {
        const lastStep = result.steps[result.steps.length - 1]
        setCumulative(lastStep.cumulative_reward || 0)
        setStep(result.total_steps || 0)
        setDone(true)
        setLogs(result.steps.map(s => ({
          step: s.step,
          action_type: s.action_type,
          content: s.content,
          reward: s.reward,
          reward_reason: s.reward_reason,
          cumulative_reward: s.cumulative_reward,
        })))
        setGradeResult(result.grade)
      }
      showToast(`AI Agent finished! Score: ${result.grade?.score?.toFixed(2)}`, 'success')
    } catch (err) {
      showToast(`Agent failed: ${err.message}`)
    } finally {
      setAgentLoading(false)
    }
  }, [task, seed, showToast])

  const handleGrade = useCallback(async () => {
    setGrading(true)
    try {
      const result = await gradeEpisode()
      setGradeResult(result)
      showToast(`Graded: ${result.score?.toFixed(2)}/${result.max_score?.toFixed(2)}`, 'success')
    } catch (err) {
      showToast(`Grade failed: ${err.message}`)
    } finally {
      setGrading(false)
    }
  }, [showToast])

  const handleTaskChange = useCallback((newTask) => {
    setTask(newTask)
    // auto reset on task change
  }, [])

  return (
    <div className={`min-h-screen bg-grid text-slate-100 ${darkMode ? 'dark' : ''}`}>
      {/* Gradient orbs */}
      <div className="fixed inset-0 pointer-events-none overflow-hidden z-0">
        <div className="absolute top-0 left-1/4 w-96 h-96 bg-blue-500/5 rounded-full blur-3xl" />
        <div className="absolute bottom-0 right-1/4 w-96 h-96 bg-violet-500/5 rounded-full blur-3xl" />
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[600px] bg-emerald-500/3 rounded-full blur-3xl" />
      </div>

      {/* Main content */}
      <div className="relative z-10 max-w-7xl mx-auto px-4 py-6 space-y-5">

        {/* ── HEADER ── */}
        <motion.header
          className="glass-card px-6 py-4"
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.4 }}
        >
          <div className="flex flex-col lg:flex-row lg:items-center gap-4">
            {/* Logo + title */}
            <div className="flex items-center gap-3 flex-shrink-0">
              <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-blue-500 to-violet-600 flex items-center justify-center shadow-lg shadow-blue-500/30">
                <Inbox className="w-5 h-5 text-white" />
              </div>
              <div>
                <h1 className="font-bold text-lg leading-none">
                  <span className="gradient-text">OpenEnv</span>
                  <span className="text-slate-300"> · Email Triage</span>
                </h1>
                <p className="text-slate-600 text-xs mt-0.5">Local AI Dashboard</p>
              </div>
            </div>

            {/* Controls row */}
            <div className="flex flex-wrap items-center gap-3 flex-1">
              <TaskSelector
                selected={task}
                onChange={handleTaskChange}
                disabled={loading || agentLoading}
              />

              <StepControls
                onReset={handleReset}
                loading={loading && !agentLoading}
                observation={observation}
                seed={seed}
                onSeedChange={setSeed}
              />

              <AgentRunner
                onRun={handleRunAgent}
                loading={agentLoading}
                result={agentResult}
                task={task}
              />

              {/* Grade button */}
              {observation && done && (
                <motion.button
                  onClick={handleGrade}
                  disabled={grading}
                  whileHover={{ scale: 1.03 }}
                  whileTap={{ scale: 0.97 }}
                  initial={{ opacity: 0, scale: 0.8 }}
                  animate={{ opacity: 1, scale: 1 }}
                  className="flex items-center gap-2 px-3 py-2 rounded-xl border border-yellow-500/40
                    bg-yellow-500/10 text-yellow-300 text-sm font-semibold
                    hover:bg-yellow-500/20 transition-all"
                >
                  <Sparkles className="w-4 h-4" />
                  {grading ? 'Grading...' : 'Grade'}
                </motion.button>
              )}
            </div>

            {/* Right cluster */}
            <div className="flex items-center gap-3 flex-shrink-0 ml-auto">
              {/* AI status */}
              <div className={`flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium border ${
                aiStatus === 'ok'
                  ? 'border-emerald-500/30 bg-emerald-500/10 text-emerald-400'
                  : aiStatus === 'error'
                    ? 'border-red-500/30 bg-red-500/10 text-red-400'
                    : 'border-slate-700 bg-slate-800 text-slate-500'
              }`}>
                {aiStatus === 'ok' ? <Wifi className="w-3 h-3" /> : <WifiOff className="w-3 h-3" />}
                {aiStatus === 'ok' ? 'AI Online' : aiStatus === 'error' ? 'AI Offline' : 'Checking...'}
              </div>

              {/* Dark mode toggle */}
              <button
                onClick={() => setDarkMode(d => !d)}
                className="w-8 h-8 rounded-lg bg-slate-800 border border-slate-700 flex items-center justify-center
                  text-slate-400 hover:text-slate-200 hover:border-slate-600 transition-all"
              >
                {darkMode ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
              </button>
            </div>
          </div>
        </motion.header>

        {/* ── MAIN GRID ── */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-5" style={{ minHeight: '480px' }}>
          {/* Left: Email Viewer */}
          <div className="min-h-[400px] lg:min-h-0">
            <EmailViewer observation={observation} />
          </div>

          {/* Right: Action Panel */}
          <div className="min-h-[400px] lg:min-h-0">
            <ActionPanel
              observation={observation}
              onStep={handleStep}
              loading={loading}
              done={done}
            />
          </div>
        </div>

        {/* ── BOTTOM GRID: Reward + Agent Result + Logs ── */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
          {/* Reward panel takes 1 col */}
          <RewardPanel
            reward={reward}
            cumulative={cumulative}
            done={done}
            step={step}
            maxSteps={maxSteps}
            gradeResult={gradeResult}
          />

          {/* Agent result (if any) */}
          <AnimatePresence>
            {agentResult ? (
              <AgentResultCard result={agentResult} onClose={() => setAgentResult(null)} />
            ) : (
              /* Placeholder when no agent result */
              <div className="glass-card p-5 flex flex-col items-center justify-center gap-3 text-center">
                <div className="w-12 h-12 rounded-2xl bg-violet-500/10 flex items-center justify-center">
                  <Sparkles className="w-6 h-6 text-violet-400/40" />
                </div>
                <p className="text-slate-600 text-sm">Click <span className="text-violet-400">Run AI Agent</span> to auto-play</p>
                <p className="text-slate-700 text-xs">The local AI will classify and respond</p>
              </div>
            )}
          </AnimatePresence>

          {/* Log Panel */}
          <LogPanel logs={logs} onClear={() => setLogs([])} />
        </div>
      </div>

      {/* Toast */}
      <Toast toast={toast} />
    </div>
  )
}
