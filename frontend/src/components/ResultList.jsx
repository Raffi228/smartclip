import React from 'react';

const ResultList = ({ results }) => {
    if (!results || results.length === 0) return null;

    return (
        <div className="results-section">
            <h2 style={{ marginBottom: '1.5rem' }}>Highlights ({results.length})</h2>
            <div style={{ display: 'grid', gap: '1.5rem' }}>
                {results.map((clip) => (
                    <div key={clip.id} className="card" style={{ marginBottom: 0, display: 'flex', gap: '1.5rem', alignItems: 'center' }}>
                        <video
                            src={clip.url}
                            controls
                            style={{ width: '200px', borderRadius: '8px', backgroundColor: '#000' }}
                        />
                        <div style={{ flex: 1 }}>
                            <h3 style={{ margin: '0 0 0.5rem 0' }}>{clip.title}</h3>
                            <p style={{ margin: '0 0 0.5rem 0', color: 'var(--text-secondary)' }}>{clip.description}</p>
                            <span style={{
                                display: 'inline-block',
                                padding: '0.25rem 0.5rem',
                                background: '#e1e4e8',
                                borderRadius: '4px',
                                fontSize: '0.85rem'
                            }}>
                                Duration: {clip.duration}
                            </span>
                        </div>
                        <div>
                            <a href={clip.url} download className="btn" style={{ textDecoration: 'none' }}>
                                Download
                            </a>
                        </div>
                    </div>
                ))}
            </div>
        </div>
    );
};

export default ResultList;
