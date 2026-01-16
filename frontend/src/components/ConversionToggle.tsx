import React from 'react';

interface ConversionToggleProps {
    mode: 'braille-to-text' | 'text-to-braille';
    onChange: (mode: 'braille-to-text' | 'text-to-braille') => void;
}

export const ConversionToggle: React.FC<ConversionToggleProps> = ({ mode, onChange }) => {
    return (
        <div style={{
            display: 'inline-flex',
            background: 'rgba(255,255,255,0.03)',
            borderRadius: '2rem',
            padding: '4px',
            border: '1px solid var(--glass-border)'
        }}>
            <button
                onClick={() => onChange('braille-to-text')}
                style={{
                    background: mode === 'braille-to-text' ? 'var(--primary)' : 'transparent',
                    color: mode === 'braille-to-text' ? 'white' : 'var(--text-muted)',
                    borderRadius: '2rem',
                    padding: '8px 16px',
                    fontSize: '13px',
                    boxShadow: mode === 'braille-to-text' ? '0 4px 12px rgba(99,102,241,0.3)' : 'none'
                }}
            >
                Braille → Text
            </button>
            <button
                onClick={() => onChange('text-to-braille')}
                style={{
                    background: mode === 'text-to-braille' ? 'var(--primary)' : 'transparent',
                    color: mode === 'text-to-braille' ? 'white' : 'var(--text-muted)',
                    borderRadius: '2rem',
                    padding: '8px 16px',
                    fontSize: '13px',
                    boxShadow: mode === 'text-to-braille' ? '0 4px 12px rgba(99,102,241,0.3)' : 'none'
                }}
            >
                Text → Braille
            </button>
        </div>
    );
};
