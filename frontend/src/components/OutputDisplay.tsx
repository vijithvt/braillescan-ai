import React, { useState } from 'react';
import { Download, Volume2, Copy, Check, Loader2, Image as ImageIcon } from 'lucide-react';
import { brailleApi, API_BASE_URL } from '../services/api';

interface OutputDisplayProps {
    result: {
        merged_text: string;
        confidence: number;
        pages: any[];
    };
    language: string;
    mode: 'braille-to-text' | 'text-to-braille';
    originalText?: string;
}

export const OutputDisplay: React.FC<OutputDisplayProps> = ({ result, language, mode, originalText }) => {
    const [text, setText] = useState(result.merged_text);
    const [copied, setCopied] = useState(false);
    const [exporting, setExporting] = useState(false);
    const [speaking, setSpeaking] = useState(false);

    const handleCopy = () => {
        navigator.clipboard.writeText(text);
        setCopied(true);
        setTimeout(() => setCopied(false), 2000);
    };

    const handleDownloadPDF = async () => {
        setExporting(true);
        try {
            const { pdf_url } = await brailleApi.generatePDF(text, language);
            window.open(`${API_BASE_URL}${pdf_url}`, '_blank');
        } catch (err) {
            alert('Failed to generate PDF');
        } finally {
            setExporting(false);
        }
    };

    const handleDownloadImage = async () => {
        setExporting(true);
        try {
            const { image_url } = await brailleApi.brailleToImage(text, language);
            const link = document.createElement('a');
            link.href = `${API_BASE_URL}${image_url}`;
            link.download = image_url.split('/').pop() || 'export.png';
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
        } catch (err) {
            alert('Failed to generate image');
        } finally {
            setExporting(false);
        }
    };

    const handleTTS = async () => {
        setSpeaking(true);
        try {
            const ttsTarget = mode === 'text-to-braille' ? originalText : text;
            const { audio_url } = await brailleApi.textToSpeech(text, language, ttsTarget);
            const audio = new Audio(`${API_BASE_URL}${audio_url}`);
            audio.play();
        } catch (err) {
            alert('Failed to play audio');
        } finally {
            setSpeaking(false);
        }
    };

    return (
        <div className="glass-card animate-fade-in" style={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
                <h2>{mode === 'braille-to-text' ? 'Extracted Text' : 'Braille Translation'}</h2>
                <div style={{ display: 'flex', gap: '0.5rem' }}>
                    <span style={{
                        fontSize: '12px',
                        background: mode === 'braille-to-text'
                            ? (result.confidence > 0.9 ? 'rgba(16, 185, 129, 0.2)' : 'rgba(245, 158, 11, 0.2)')
                            : 'rgba(99, 102, 241, 0.2)',
                        color: mode === 'braille-to-text'
                            ? (result.confidence > 0.9 ? '#10b981' : '#f59e0b')
                            : 'var(--primary)',
                        padding: '4px 8px',
                        borderRadius: '12px',
                        fontWeight: '600'
                    }}>
                        {mode === 'braille-to-text' ? `${Math.round(result.confidence * 100)}% Confidence` : 'Exact Translation'}
                    </span>
                </div>
            </div>

            <div style={{ position: 'relative', flex: 1 }}>
                <textarea
                    value={text}
                    onChange={(e) => setText(e.target.value)}
                    className="output-textarea"
                    style={{
                        width: '100%',
                        minHeight: '250px',
                        background: 'rgba(0,0,0,0.2)',
                        border: '1px solid var(--glass-border)',
                        borderRadius: '0.75rem',
                        padding: '1.25rem',
                        color: 'white',
                        fontSize: mode === 'text-to-braille' ? '1.8rem' : '1.1rem',
                        lineHeight: '1.6',
                        resize: 'vertical',
                        fontFamily: mode === 'text-to-braille' ? 'monospace' : (language === 'ml' ? "'Meera', 'Kartika', sans-serif" : 'inherit'),
                        letterSpacing: mode === 'text-to-braille' ? '4px' : 'normal'
                    }}
                    aria-label="Resulting Output"
                />

                <div style={{
                    position: 'absolute',
                    bottom: '12px',
                    right: '12px',
                    fontSize: '12px',
                    color: 'var(--text-muted)'
                }}>
                    {text.length} {mode === 'text-to-braille' ? 'cells' : 'characters'}
                </div>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '0.75rem', marginTop: '1.5rem' }}>
                <button className="secondary" onClick={handleCopy} title="Copy to clipboard">
                    {copied ? <Check size={18} color="var(--accent)" /> : <Copy size={18} />}
                    {copied ? 'Copied' : 'Copy'}
                </button>

                <button
                    className="secondary"
                    onClick={handleTTS}
                    disabled={speaking}
                    title="Listen to translation"
                >
                    {speaking ? <Loader2 size={18} className="animate-spin" /> : <Volume2 size={18} />}
                    Listen
                </button>

                <button
                    className="secondary"
                    onClick={handleDownloadImage}
                    disabled={exporting}
                    title="Download as PNG"
                >
                    {exporting ? <Loader2 size={18} className="animate-spin" /> : <ImageIcon size={18} />}
                    Image
                </button>

                <button
                    onClick={handleDownloadPDF}
                    disabled={exporting}
                    title="Download as PDF"
                >
                    {exporting ? <Loader2 size={18} className="animate-spin" /> : <Download size={18} />}
                    PDF
                </button>
            </div>
        </div>
    );
};
