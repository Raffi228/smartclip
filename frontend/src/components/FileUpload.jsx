import React, { useState } from 'react';

const FileUpload = ({ onUpload, isProcessing }) => {
    const [videoFile, setVideoFile] = useState(null);
    const [subFile, setSubFile] = useState(null);

    const handleSubmit = (e) => {
        e.preventDefault();
        if (videoFile && subFile) {
            onUpload(videoFile, subFile);
        }
    };

    return (
        <div className="card">
            <h2 style={{ marginTop: 0 }}>Upload Files</h2>
            <form onSubmit={handleSubmit}>
                <div style={{ marginBottom: '1rem' }}>
                    <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: 500 }}>Video File</label>
                    <input
                        type="file"
                        accept="video/*"
                        onChange={(e) => setVideoFile(e.target.files[0])}
                        disabled={isProcessing}
                        style={{ width: '100%' }}
                    />
                </div>

                <div style={{ marginBottom: '1.5rem' }}>
                    <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: 500 }}>Subtitle File (TXT)</label>
                    <input
                        type="file"
                        accept=".txt,.srt"
                        onChange={(e) => setSubFile(e.target.files[0])}
                        disabled={isProcessing}
                        style={{ width: '100%' }}
                    />
                    <small style={{ color: 'var(--text-secondary)' }}>Format: [MM:SS] Text content</small>
                </div>

                <button
                    type="submit"
                    className="btn"
                    disabled={!videoFile || !subFile || isProcessing}
                    style={{ width: '100%' }}
                >
                    {isProcessing ? 'Processing...' : 'Start Extraction'}
                </button>
            </form>
        </div>
    );
};

export default FileUpload;
