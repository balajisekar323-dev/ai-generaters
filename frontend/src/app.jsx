import { useState } from 'react'
import './App.css'
import UploadBox from '../components/UploadBox'
import ResultCard from '../components/ResultCard'
import Loader from '../components/Loader'

function App() {
  const [file, setFile] = useState(null)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)

  const handleFile = (f) => {
    setFile(f)
    setResult(null)
    setError(null)
  }

  const handleUpload = async () => {
    if (!file) return setError('Please select a video file')
    setLoading(true)
    setError(null)
    try {
      const form = new FormData()
      form.append('file', file)

      const res = await fetch('/api/generate', {
        method: 'POST',
        body: form,
      })

      const data = await res.json()
      if (!res.ok) {
        const message = data.detail || data.error || `Server error ${res.status}`
        throw new Error(message)
      }

      let parsed = data.result
      if (typeof parsed === 'string') {
        try {
          parsed = JSON.parse(parsed)
        } catch (e) {
          // keep raw text
        }
      }

      setResult(parsed)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="app-root">
      <header className="app-header">
        <h1>AI Caption & Hook Generator</h1>
        <p>Upload a short video and get captions, hooks, hashtags and summary.</p>
      </header>

      <main className="app-main">
        <UploadBox onFile={handleFile} onSubmit={handleUpload} file={file} />

        {loading && <Loader />}

        {error && <div className="error">{error}</div>}

        {result && (
          <section className="results">
            <h2>Generated Output</h2>
            <ResultCard data={result} />
          </section>
        )}
      </main>

      <footer className="app-footer">Powered by Gemini API (configure .env)</footer>
    </div>
  )
}

export default App
