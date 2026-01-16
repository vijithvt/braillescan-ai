import React, { useEffect, useState } from 'react';
import { Calendar, Trash2 } from 'lucide-react';

interface HistoryItem {
    id: string;
    timestamp: string;
    language: string;
    text: string;
    type: string;
}

interface HistoryPanelProps {
    onItemSelect: (item: HistoryItem) => void;
}

export const HistoryPanel: React.FC<HistoryPanelProps> = ({ onItemSelect }) => {
    const [history, setHistory] = useState<HistoryItem[]>([]);

    useEffect(() => {
        const data = JSON.parse(localStorage.getItem('braille_history') || '[]');
        setHistory(data);
    }, []);

    const clearHistory = () => {
        localStorage.removeItem('braille_history');
        setHistory([]);
    };

    const deleteItem = (e: React.MouseEvent, id: string) => {
        e.stopPropagation();
        const updated = history.filter(item => item.id !== id);
        setHistory(updated);
        localStorage.setItem('braille_history', JSON.stringify(updated));
    };

    if (history.length === 0) {
        return (
            <div style={{ textAlign: 'center', padding: '2rem', color: 'var(--text-muted)' }}>
                No conversion history yet.
            </div>
        );
    }

    return (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', maxHeight: '70vh', overflowY: 'auto', paddingRight: '0.5rem' }}>
            {history.map((item) => (
                <div
                    key={item.id}
                    onClick={() => onItemSelect(item)}
                    style={{
                        padding: '1rem',
                        background: 'rgba(255,255,255,0.03)',
                        borderRadius: '0.75rem',
                        cursor: 'pointer',
                        border: '1px solid var(--glass-border)',
                        transition: 'all 0.2s',
                        position: 'relative'
                    }}
                    className="history-item"
                >
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.5rem', fontSize: '11px', color: 'var(--text-muted)' }}>
                        <Calendar size={12} />
                        {new Date(item.timestamp).toLocaleDateString()}
                        <span style={{
                            background: 'rgba(99, 102, 241, 0.2)',
                            color: 'var(--primary)',
                            padding: '2px 6px',
                            borderRadius: '4px',
                            marginLeft: 'auto'
                        }}>
                            {item.language.toUpperCase()}
                        </span>
                    </div>
                    <p style={{
                        fontSize: '13px',
                        display: '-webkit-box',
                        WebkitLineClamp: 2,
                        WebkitBoxOrient: 'vertical',
                        overflow: 'hidden',
                        margin: 0,
                        color: 'var(--text-main)'
                    }}>
                        {item.text}
                    </p>
                    <button
                        onClick={(e) => deleteItem(e, item.id)}
                        style={{
                            position: 'absolute',
                            top: '10px',
                            right: '10px',
                            padding: '4px',
                            background: 'transparent',
                            opacity: 0.3
                        }}
                        className="delete-btn"
                    >
                        <Trash2 size={12} />
                    </button>
                </div>
            ))}
            <button
                className="secondary"
                onClick={clearHistory}
                style={{ marginTop: '1rem', width: '100%', fontSize: '12px', padding: '0.5rem' }}
            >
                Clear History
            </button>

            <style>{`
        .history-item:hover {
          background: rgba(255,255,255,0.08);
          border-color: var(--primary);
        }
        .history-item:hover .delete-btn {
          opacity: 1;
          color: var(--error);
        }
        .history-item::-webkit-scrollbar {
          width: 4px;
        }
        .history-item::-webkit-scrollbar-thumb {
          background: var(--glass-border);
          border-radius: 4px;
        }
      `}</style>
        </div>
    );
};
