import { useState } from 'react'

const API_BASE = import.meta.env.VITE_API_BASE ?? 'http://localhost:8000'

export function App() {
  const [resume, setResume] = useState(null)
  const [jobDescription, setJobDescription] = useState('')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const onAnalyze = async () => {
    if (!resume) {
      setError('Please upload a resume file first.')
      return
    }
    setLoading(true)
    setError('')

    try {
      const form = new FormData()
      form.append('resume', resume)
      if (jobDescription.trim()) form.append('job_description', jobDescription.trim())

      const res = await fetch(`${API_BASE}/analyze`, {
        method: 'POST',
        body: form,
      })
      if (!res.ok) {
        const payload = await res.json()
        throw new Error(payload.detail || 'Analysis failed')
      }
      setResult(await res.json())
    } catch (err) {
      setError(err.message)
      setResult(null)
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="container">
      <h1>ResumeLens</h1>
      <p className="subtitle">ATS resume analysis with practical suggestions.</p>

      <section className="card">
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

        <button disabled={loading} onClick={onAnalyze}>
          {loading ? 'Analyzing...' : 'Analyze'}
        </button>

        {error && <p className="error">{error}</p>}
      </section>

      {result && (
        <section className="card results">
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
