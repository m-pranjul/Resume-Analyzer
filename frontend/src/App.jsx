import { useEffect, useMemo, useState } from 'react'
import { Logo } from './components/Logo'

const API_BASE = import.meta.env.VITE_API_BASE ?? 'http://localhost:8000'
const PROCESS_STEPS = [
  'Uploading resume...',
  'Parsing your resume structure...',
  'Matching against ATS patterns...',
  'Curating personalized suggestions...',
  'Finalizing report...',
]

const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms))

export function App() {
  const [resume, setResume] = useState(null)
  const [jobDescription, setJobDescription] = useState('')
  const [jobDescriptionFile, setJobDescriptionFile] = useState(null)
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [stepIndex, setStepIndex] = useState(0)
  const [isDark, setIsDark] = useState(false)

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', isDark ? 'dark' : 'light')
  }, [isDark])

  useEffect(() => {
    if (!loading) return undefined
    const interval = setInterval(() => {
      setStepIndex((current) => Math.min(current + 1, PROCESS_STEPS.length - 1))
    }, 850)
    return () => clearInterval(interval)
  }, [loading])

  const progress = useMemo(() => ((stepIndex + 1) / PROCESS_STEPS.length) * 100, [stepIndex])

  const onAnalyze = async () => {
    if (!resume) {
      setError('Please upload a resume file first.')
      return
    }
    setLoading(true)
    setError('')
    setStepIndex(0)

    try {
      const form = new FormData()
      form.append('resume', resume)
      if (jobDescription.trim()) form.append('job_description', jobDescription.trim())
      if (jobDescriptionFile) form.append('job_description_file', jobDescriptionFile)

      const request = fetch(`${API_BASE}/analyze`, {
        method: 'POST',
        body: form,
      })

      await wait(1800)
      const res = await request
      if (!res.ok) {
        const payload = await res.json()
        throw new Error(payload.detail || 'Analysis failed')
      }
      await wait(900)
      setStepIndex(PROCESS_STEPS.length - 1)
      setResult(await res.json())
    } catch (err) {
      setError(err.message)
      setResult(null)
    } finally {
      await wait(350)
      setLoading(false)
    }
  }

  return (
    <main className="container">
      <header className="header-row">
        <Logo />
        <button className="theme-toggle" onClick={() => setIsDark((v) => !v)}>
          {isDark ? '☀️ Light' : '🌙 Dark'}
        </button>
      </header>

      <section className="card elevated">
        <label>
          Resume (PDF / DOCX / TXT)
          <input type="file" accept=".pdf,.docx,.txt" onChange={(e) => setResume(e.target.files?.[0] ?? null)} />
        </label>

        <label>
          Job Description (Optional)
          <textarea
            rows="7"
            value={jobDescription}
            onChange={(e) => setJobDescription(e.target.value)}
            placeholder="Paste the target job description for stronger keyword matching..."
          />
        </label>

        <label>
          Job Description File (Optional: PDF / DOCX / TXT)
          <input
            type="file"
            accept=".pdf,.docx,.txt"
            onChange={(e) => setJobDescriptionFile(e.target.files?.[0] ?? null)}
          />
        </label>

        <button disabled={loading} onClick={onAnalyze}>
          {loading ? 'Analyzing...' : 'Analyze'}
        </button>

        {loading && (
          <div className="processing" aria-live="polite">
            <div className="progress-track">
              <div className="progress-fill" style={{ width: `${progress}%` }} />
            </div>
            <p>{PROCESS_STEPS[stepIndex]}</p>
          </div>
        )}

        {error && <p className="error">{error}</p>}
      </section>

      {result && (
        <section className="card results fade-in">
          <h2>ATS Score: {result.ats_score}/100</h2>

          <h3>Section Scores</h3>
          <ul>
            {Object.entries(result.section_scores).map(([key, value]) => (
              <li key={key}>
                <strong>{key.replace('_', ' ')}:</strong> {value}
              </li>
            ))}
          </ul>

          <h3>Top Suggestions</h3>
          <ol>
            {result.suggestions.map((s, idx) => (
              <li key={`${s.category}-${idx}`}>
                <strong>[{s.priority.toUpperCase()}] {s.category}:</strong> {s.message}
              </li>
            ))}
          </ol>

          {result.missing_keywords.length > 0 && (
            <>
              <h3>Missing Keywords</h3>
              <p>{result.missing_keywords.join(', ')}</p>
            </>
          )}
        </section>
      )}
    </main>
  )
}
