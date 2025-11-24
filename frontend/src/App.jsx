import React, { useState } from 'react';
import axios from 'axios';
import FileUpload from './components/FileUpload';
import ResultList from './components/ResultList';

function App() {
  const [isProcessing, setIsProcessing] = useState(false);
  const [results, setResults] = useState([]);
  const [error, setError] = useState(null);

  const handleUpload = async (videoFile, subFile) => {
    setIsProcessing(true);
    setError(null);
    setResults([]);

    const formData = new FormData();
    formData.append('video', videoFile);
    formData.append('subtitle', subFile);

    try {
      // Assuming backend is on localhost:8000
      const response = await axios.post('http://localhost:8000/process', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });
      setResults(response.data);
    } catch (err) {
      console.error(err);
      setError(err.response?.data?.detail || 'An error occurred during processing.');
    } finally {
      setIsProcessing(false);
    }
  };

  return (
    <div className="container">
      <header className="header">
        <h1>SmartClip 智剪</h1>
        <p style={{ color: 'var(--text-secondary)', fontSize: '1.1rem' }}>
          AI-powered video highlight extraction tool
        </p>
      </header>

      <main>
        <FileUpload onUpload={handleUpload} isProcessing={isProcessing} />

        {isProcessing && (
          <div className="card" style={{ textAlign: 'center', padding: '3rem' }}>
            <div className="progress-bar">
              <div className="progress-fill" style={{ width: '100%', animation: 'progress 2s infinite' }}></div>
            </div>
            <p style={{ marginTop: '1rem', color: 'var(--text-secondary)' }}>
              Analyzing video and extracting highlights... This may take a while.
            </p>
            <style>{`
              @keyframes progress {
                0% { width: 0%; transform: translateX(-100%); }
                100% { width: 100%; transform: translateX(100%); }
              }
            `}</style>
          </div>
        )}

        {error && (
          <div className="card" style={{ borderLeft: '4px solid #ff4757' }}>
            <h3 style={{ color: '#ff4757', marginTop: 0 }}>Error</h3>
            <p>{error}</p>
          </div>
        )}

        <ResultList results={results} />
      </main>
    </div>
  );
}

export default App;
