import React, { useState } from 'react'
import axios from 'axios'
import './App.css'

const API_BASE_URL = 'http://localhost:8000'

function App() {
  // Repository state
  const [testRepoUrl, setTestRepoUrl] = useState('')
  const [testCommand, setTestCommand] = useState('pytest -v')
  const [repositoryCreated, setRepositoryCreated] = useState(null)
  const [availableTests, setAvailableTests] = useState([])
  const [testsFetched, setTestsFetched] = useState(false)
  
  // Submission state
  const [submissionUrl, setSubmissionUrl] = useState('')
  const [selectedTests, setSelectedTests] = useState([])
  
  // UI state
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [success, setSuccess] = useState(null)
  const [results, setResults] = useState(null)

  // Fetch test files from repository
  const handleFetchTestFiles = async () => {
    if (!testRepoUrl.trim()) {
      setError('Please enter a test repository URL')
      return
    }

    setLoading(true)
    setError(null)
    setSuccess(null)
    setAvailableTests([])
    setTestsFetched(false)
    setSelectedTests([])

    try {
      const response = await axios.get(`${API_BASE_URL}/repositories/test-files`, {
        params: { url: testRepoUrl }
      })
      
      setAvailableTests(response.data)
      setSelectedTests([]) // Don't auto-select, let user choose
      setTestsFetched(true)
      setSuccess(`Found ${response.data.length} test file(s)! Please select the tests you want to run.`)
      setTimeout(() => setSuccess(null), 5000)
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to fetch test files')
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  const handleTestToggle = (testFile) => {
    setSelectedTests((prev) =>
      prev.includes(testFile)
        ? prev.filter((t) => t !== testFile)
        : [...prev, testFile]
    )
  }

  // Create repository
  const handleCreateRepository = async (e) => {
    e.preventDefault()
    if (!testRepoUrl.trim()) {
      setError('Please enter a test repository URL')
      return
    }
    if (!testsFetched) {
      setError('Please fetch test files first')
      return
    }
    if (selectedTests.length === 0) {
      setError('Please select at least one test file')
      return
    }

    setLoading(true)
    setError(null)
    setSuccess(null)

    try {
      const response = await axios.post(`${API_BASE_URL}/repositories`, {
        github_url: testRepoUrl,
        test_command: testCommand,
        default_branch: 'main',
        timeout_seconds: 300,
        max_memory_mb: 1024,
        description: 'Test repository'
      })
      setRepositoryCreated(response.data)
      setSuccess('Repository created successfully!')
      setTimeout(() => setSuccess(null), 3000)
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to create repository')
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  // Submit evaluation
  const handleSubmitEvaluation = async (e) => {
    e.preventDefault()
    if (!submissionUrl.trim()) {
      setError('Please enter a submission URL')
      return
    }
    if (!repositoryCreated) {
      setError('Please create a repository first')
      return
    }
    if (selectedTests.length === 0) {
      setError('Please select at least one test case')
      return
    }

    setLoading(true)
    setError(null)
    setSuccess(null)
    setResults(null)

    try {
      const response = await axios.post(`${API_BASE_URL}/submissions`, {
        repository_id: repositoryCreated.id,
        submission_url: submissionUrl,
        branch: 'main',
        test_files: selectedTests
      })
      
      setResults(response.data)
      setSubmissionUrl('')
      setSuccess('Submission created! Polling for results...')
      
      // Poll for results
      pollResults(response.data.id)
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to submit evaluation')
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  const pollResults = async (id) => {
    let attempts = 0
    const maxAttempts = 30

    while (attempts < maxAttempts) {
      try {
        const response = await axios.get(`${API_BASE_URL}/submissions/${id}`)
        setResults(response.data)

        if (response.data.status === 'COMPLETED' || response.data.status === 'FAILED') {
          return
        }

        attempts++
        await new Promise(resolve => setTimeout(resolve, 2000))
      } catch (err) {
        console.error('Error polling:', err)
        attempts++
        await new Promise(resolve => setTimeout(resolve, 2000))
      }
    }
  }

  // Extract test report from stdout
  const extractReport = (stdout) => {
    if (!stdout) return null
    
    // Look for content between long lines of equals signs that contains "STUDENT ASSIGNMENT"
    const lines = stdout.split('\n')
    let reportStart = -1
    let reportEnd = -1
    
    for (let i = 0; i < lines.length; i++) {
      if (lines[i].includes('STUDENT ASSIGNMENT')) {
        // Found the report, now find the boundaries
        for (let j = i - 1; j >= 0; j--) {
          if (lines[j].trim().startsWith('=')) {
            reportStart = j
            break
          }
        }
        for (let j = i + 1; j < lines.length; j++) {
          if (lines[j].includes('EXCELLENT') || lines[j].includes('GOOD') || 
              lines[j].includes('FAIR') || lines[j].includes('NEEDS IMPROVEMENT') ||
              (lines[j].trim().startsWith('=') && j > i + 5)) {
            reportEnd = j
            break
          }
        }
        if (reportStart >= 0 && reportEnd > reportStart) {
          return lines.slice(reportStart, reportEnd + 1).join('\n')
        }
      }
    }
    
    return null
  }

  // Parse report content into structured data
  const parseReport = (report) => {
    if (!report) return null
    
    const lines = report.split('\n')
    const result = {
      title: '',
      tests: [],
      summary: {},
      score: null
    }

    let inTests = false
    let inSummary = false
    let inErrors = false

    lines.forEach((line) => {
      if (line.includes('STUDENT ASSIGNMENT TEST REPORT')) {
        result.title = line.trim()
      } else if (line.includes('Test') && (line.includes('PASSED') || line.includes('FAILED'))) {
        inTests = true
        inSummary = false
        inErrors = false
        result.tests.push({
          text: line.trim(),
          passed: line.includes('PASSED')
        })
      } else if (line.includes('SUMMARY')) {
        inSummary = true
        inTests = false
        inErrors = false
      } else if (line.includes('ERRORS FOUND')) {
        inErrors = true
        inSummary = false
      } else if (inSummary && line.includes('Tests Passed:')) {
        const match = line.match(/(\d+)\/(\d+)/)
        if (match) {
          result.summary.passed = match[1]
          result.summary.total = match[2]
        }
      } else if (inSummary && line.includes('Tests Failed:')) {
        const match = line.match(/(\d+)\/(\d+)/)
        if (match) {
          result.summary.failed = match[1]
        }
      } else if (line.includes('FINAL SCORE:')) {
        const match = line.match(/(\d+\.?\d*)\/10/)
        if (match) {
          result.score = parseFloat(match[1])
        }
      }
    })

    return result
  }

  return (
    <div className="app-container">
      <div className="card">
        <div className="header">
          <h1>Code Evaluation Platform</h1>
          <p>Evaluate your code with automated test cases</p>
        </div>

        {error && <div className="error-message">{error}</div>}
        {success && <div className="success-message">{success}</div>}

        {!repositoryCreated ? (
          <>
            <form className="form" onSubmit={(e) => { e.preventDefault() }}>
              <h2>Step 1: Fetch Test Files</h2>
              <p className="step-description">Enter your test repository URL to discover available test files</p>
              
              <div className="form-group">
                <label htmlFor="test-repo-url">Test Repository URL</label>
                <input
                  id="test-repo-url"
                  type="url"
                  placeholder="https://github.com/username/test-repository"
                  value={testRepoUrl}
                  onChange={(e) => setTestRepoUrl(e.target.value)}
                  disabled={loading || testsFetched}
                  className="input"
                />
              </div>

              <div className="form-group">
                <label htmlFor="test-command">Test Command</label>
                <input
                  id="test-command"
                  type="text"
                  placeholder="pytest -v"
                  value={testCommand}
                  onChange={(e) => setTestCommand(e.target.value)}
                  disabled={loading || testsFetched}
                  className="input"
                />
              </div>

              {!testsFetched && (
                <button
                  type="button"
                  onClick={handleFetchTestFiles}
                  disabled={loading}
                  className="btn-primary"
                >
                  {loading ? 'Fetching...' : 'Fetch Test Files'}
                </button>
              )}
            </form>

            {testsFetched && availableTests.length > 0 && (
              <form onSubmit={handleCreateRepository} className="form">
                <h2>Step 2: Select & Create Repository</h2>
                <p className="step-description">Select the test cases you want to run, then create the repository</p>
                
                <div className="form-group">
                  <label>Available Test Files ({availableTests.length})</label>
                  <div className="test-cases-grid">
                    {availableTests.map((test, idx) => (
                      <div key={idx} className="test-case-item">
                        <input
                          type="checkbox"
                          id={`test-${idx}`}
                          checked={selectedTests.includes(test)}
                          onChange={() => handleTestToggle(test)}
                          disabled={loading}
                        />
                        <label htmlFor={`test-${idx}`} title={test}>
                          {test.split('/').slice(-2).join('/')}
                        </label>
                      </div>
                    ))}
                  </div>
                </div>

                {selectedTests.length > 0 && (
                  <div className="selected-tests-summary">
                    <strong>Selected Tests ({selectedTests.length}):</strong>
                    <ul style={{ fontSize: '0.9em', margin: '0.5rem 0', paddingLeft: '1.5rem' }}>
                      {selectedTests.map((test, idx) => (
                        <li key={idx}>{test.split('/').slice(-2).join('/')}</li>
                      ))}
                    </ul>
                  </div>
                )}

                <div className="form-buttons">
                  <button
                    type="button"
                    onClick={() => {
                      setTestsFetched(false)
                      setAvailableTests([])
                      setSelectedTests([])
                      setError(null)
                    }}
                    className="btn-secondary"
                    disabled={loading}
                  >
                    Change Repository
                  </button>
                  <button type="submit" disabled={loading || selectedTests.length === 0} className="btn-primary">
                    {loading ? 'Creating...' : 'Create Repository'}
                  </button>
                </div>
              </form>
            )}

            {testsFetched && availableTests.length === 0 && (
              <div className="error-message">
                No test files found in the repository. Please check the repository URL and structure.
              </div>
            )}
          </>
        ) : (
          <>
            <div className="repo-info">
              <h2>Test Repository Ready</h2>
              <p><strong>URL:</strong> {repositoryCreated.github_url}</p>
              <p><strong>Command:</strong> {repositoryCreated.test_command}</p>
            </div>

            <form onSubmit={handleSubmitEvaluation} className="form">
              <h2>Step 3: Submit for Evaluation</h2>
              <p className="step-description">Enter the student submission repository URL</p>
              
              <div className="form-group">
                <label htmlFor="submission-url">Submission Repository URL</label>
                <input
                  id="submission-url"
                  type="url"
                  placeholder="https://github.com/username/submission-repository"
                  value={submissionUrl}
                  onChange={(e) => setSubmissionUrl(e.target.value)}
                  disabled={loading}
                  className="input"
                />
              </div>

              <div className="form-buttons">
                <button
                  type="button"
                  onClick={() => {
                    setRepositoryCreated(null)
                    setSubmissionUrl('')
                    setTestsFetched(false)
                    setAvailableTests([])
                    setSelectedTests([])
                    setTestRepoUrl('')
                    setTestCommand('pytest -v')
                    setError(null)
                    setResults(null)
                  }}
                  className="btn-secondary"
                  disabled={loading}
                >
                  Change Repository
                </button>
                <button type="submit" disabled={loading} className="btn-primary">
                  {loading ? 'Submitting...' : 'Submit for Evaluation'}
                </button>
              </div>
            </form>

            {results && (
              <div className="results-section">
                <h2>Evaluation Results</h2>
                <div className="result-info">
                  <p><strong>Status:</strong> <span className={`status ${results.status}`}>{results.status.toUpperCase()}</span></p>
                  {results.score !== null && results.score !== undefined && (
                    <p><strong>Score:</strong> <span style={{ fontSize: '1.2em', fontWeight: 'bold', color: results.score >= 80 ? '#4CAF50' : results.score >= 60 ? '#FFC107' : '#f44336' }}>
                      {results.score.toFixed(2)}%
                    </span></p>
                  )}
                  {results.passed_tests !== null && results.passed_tests !== undefined && (
                    <p><strong>Tests Passed:</strong> <span style={{ color: results.score >= 80 ? '#4CAF50' : '#f44336' }}>
                      {results.passed_tests} / {results.total_tests}
                    </span></p>
                  )}
                </div>

                {/* Display formatted test report if available in stdout */}
                {results.stdout && extractReport(results.stdout) && (
                  <div style={{
                    backgroundColor: '#f9f9f9',
                    border: '2px solid #4CAF50',
                    borderRadius: '6px',
                    padding: '1.5rem',
                    marginBottom: '2rem',
                    marginTop: '1.5rem'
                  }}>
                    <h3 style={{ marginTop: 0, marginBottom: '1rem', color: '#333' }}>📋 Test Report</h3>
                    <div style={{
                      backgroundColor: '#fff',
                      border: '1px solid #e0e0e0',
                      borderRadius: '4px',
                      padding: '1rem',
                      fontFamily: 'monospace',
                      whiteSpace: 'pre-wrap',
                      wordBreak: 'break-word',
                      fontSize: '0.9em',
                      lineHeight: '1.6',
                      overflowX: 'auto'
                    }}>
                      {extractReport(results.stdout)}
                    </div>
                  </div>
                )}

                {results.test_results && results.test_results.length > 0 && (
                  <div className="test-results">
                    <h3>Test Details</h3>
                    {results.test_results.map((test, idx) => (
                      <div key={idx} className={`test-result ${test.passed ? 'passed' : 'failed'}`}>
                        <div className="test-name">
                          <span className={`status-icon ${test.passed ? 'pass' : 'fail'}`}>
                            {test.passed ? '✓' : '✗'}
                          </span>
                          {test.test_name.split('::').slice(-1)[0]}
                        </div>
                        {test.error && (
                          <div className="test-error">
                            <strong>Error:</strong>
                            <pre>{test.error}</pre>
                          </div>
                        )}
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}
          </>
        )}
      </div>
    </div>
  )
}

export default App
