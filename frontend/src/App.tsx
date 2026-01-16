import { useState } from 'react';
import {
  FileText,
  History,
  X,
  Loader2,
  Languages,
  ArrowRightLeft,
  Search
} from 'lucide-react';
import { brailleApi, type BraillePage } from './services/api';

// Components
import { ImageUploader } from './components/ImageUploader';
import { OutputDisplay } from './components/OutputDisplay';
import { HistoryPanel } from './components/HistoryPanel';
import { ConversionToggle } from './components/ConversionToggle';

interface ProcessingState {
  isProcessing: boolean;
  error: string | null;
  result: {
    merged_text: string;
    pages: BraillePage[];
    confidence: number;
  } | null;
}

const App: React.FC = () => {
  const [images, setImages] = useState<string[]>([]);
  const [language, setLanguage] = useState<string>('');
  const [mode, setMode] = useState<'braille-to-text' | 'text-to-braille'>('braille-to-text');
  const [inputText, setInputText] = useState('');
  const [processing, setProcessing] = useState<ProcessingState>({
    isProcessing: false,
    error: null,
    result: null,
  });
  const [showHistory, setShowHistory] = useState(false);

  const handleProcess = async () => {
    if (!language) {
      setProcessing(p => ({ ...p, error: 'Please select a language' }));
      return;
    }

    if (mode === 'braille-to-text') {
      if (images.length === 0) {
        setProcessing(p => ({ ...p, error: 'Please upload at least one image' }));
        return;
      }

      setProcessing({ isProcessing: true, error: null, result: null });

      try {
        const data = await brailleApi.processBraille(images, language);
        setProcessing({
          isProcessing: false,
          error: null,
          result: {
            merged_text: data.merged_text,
            pages: data.pages,
            confidence: data.confidence
          },
        });

        saveToHistory(data.merged_text, 'braille-to-text');

      } catch (err: any) {
        setProcessing({
          isProcessing: false,
          error: err.response?.data?.detail || 'An error occurred during processing',
          result: null,
        });
      }
    } else {
      if (!inputText.trim()) {
        setProcessing(p => ({ ...p, error: 'Please enter text to convert' }));
        return;
      }

      setProcessing({ isProcessing: true, error: null, result: null });

      try {
        const data = await brailleApi.textToBraille(inputText, language);
        setProcessing({
          isProcessing: false,
          error: null,
          result: {
            merged_text: data.braille_text,
            pages: [],
            confidence: 1.0
          },
        });

        saveToHistory(data.braille_text, 'text-to-braille');

      } catch (err: any) {
        setProcessing({
          isProcessing: false,
          error: err.response?.data?.detail || 'An error occurred during conversion',
          result: null,
        });
      }
    }
  };

  const saveToHistory = (text: string, type: string) => {
    const historyItem = {
      id: Date.now().toString(),
      timestamp: new Date().toISOString(),
      language,
      text,
      type
    };
    const existing = JSON.parse(localStorage.getItem('braille_history') || '[]');
    localStorage.setItem('braille_history', JSON.stringify([historyItem, ...existing]));
  };

  const handleImageChange = (newImages: string[]) => {
    setImages(newImages);
    setProcessing(p => ({ ...p, error: null }));
  };

  return (
    <div className="app-container">
      <header className="animate-fade-in" style={{ textAlign: 'center', marginBottom: '1rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '1rem' }}>
          <FileText size={32} color="var(--primary)" />
          <h1>BrailleScan AI</h1>
        </div>
        <p>Accessibility-first Braille to Text conversion for Malayalam & English</p>
      </header>

      <main style={{ display: 'grid', gridTemplateColumns: showHistory ? '1fr 300px' : '1fr', gap: '2rem' }}>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
          {/* Controls Bar */}
          <div className="glass-card" style={{ display: 'flex', gap: '1rem', alignItems: 'center', flexWrap: 'wrap' }}>
            <ConversionToggle mode={mode} onChange={(m: 'braille-to-text' | 'text-to-braille') => { setMode(m); setProcessing((p: ProcessingState) => ({ ...p, result: null })); }} />

            <div className="select-wrapper" style={{ flex: 1, minWidth: '200px' }}>
              <Languages size={18} style={{ position: 'absolute', left: '12px', top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
              <select
                value={language}
                onChange={(e) => setLanguage(e.target.value)}
                style={{ paddingLeft: '2.5rem' }}
                aria-label="Select Language"
              >
                <option value="" disabled>Select Language</option>
                <option value="en">English (Grade 1/2)</option>
                <option value="ml">Malayalam (മലയാളം)</option>
              </select>
            </div>

            <button className="secondary" onClick={() => setShowHistory(!showHistory)} aria-label="Toggle History">
              <History size={20} />
              <span className="mobile-hide">History</span>
            </button>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: mode === 'braille-to-text' ? 'repeat(auto-fit, minmax(400px, 1fr))' : '1fr', gap: '2rem' }}>
            {/* Input Section */}
            <div className="glass-card animate-fade-in">
              <h2>{mode === 'braille-to-text' ? 'Braille Image Input' : 'Text Input'}</h2>
              {mode === 'braille-to-text' ? (
                <ImageUploader images={images} onChange={handleImageChange} />
              ) : (
                <textarea
                  placeholder="Type or paste text to convert to Braille..."
                  value={inputText}
                  onChange={(e) => setInputText(e.target.value)}
                  className="output-textarea"
                  style={{ width: '100%', minHeight: '200px', background: 'var(--glass-bg)', border: '1px solid var(--glass-border)', borderRadius: '0.75rem', padding: '1rem', color: 'white' }}
                />
              )}

              <button
                onClick={handleProcess}
                disabled={processing.isProcessing}
                style={{ width: '100%', marginTop: '1.5rem', padding: '1.25rem' }}
              >
                {processing.isProcessing ? (
                  <>
                    <Loader2 className="animate-spin" />
                    Processing...
                  </>
                ) : (
                  <>
                    {mode === 'braille-to-text' ? <Search size={20} /> : <ArrowRightLeft size={20} />}
                    {mode === 'braille-to-text' ? 'Convert Braille to Text' : 'Convert Text to Braille'}
                  </>
                )}
              </button>

              {processing.error && (
                <p style={{ color: 'var(--error)', marginTop: '1rem', textAlign: 'center' }}>
                  {processing.error}
                </p>
              )}
            </div>

            {/* Output Section */}
            {processing.result && (
              <div className="animate-fade-in">
                <OutputDisplay
                  result={processing.result}
                  language={language}
                  mode={mode}
                  originalText={inputText}
                />
              </div>
            )}
          </div>
        </div>

        {showHistory && (
          <aside className="glass-card animate-fade-in" style={{ height: 'fit-content', position: 'sticky', top: '2rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
              <h2>History</h2>
              <button className="secondary" style={{ padding: '0.5rem' }} onClick={() => setShowHistory(false)}>
                <X size={16} />
              </button>
            </div>
            <HistoryPanel onItemSelect={(item: any) => {
              if (item.type === 'braille-to-text') {
                setProcessing({
                  isProcessing: false,
                  error: null,
                  result: { merged_text: item.text, pages: [], confidence: 1.0 }
                });
                setLanguage(item.language);
              }
            }} />
          </aside>
        )}
      </main>

      <style>{`
        .mobile-hide {
          @media (max-width: 600px) {
            display: none;
          }
        }
        .animate-spin {
          animation: spin 1s linear infinite;
        }
        @keyframes spin {
          from { transform: rotate(0deg); }
          to { transform: rotate(360deg); }
        }
      `}</style>
    </div>
  );
};

export default App;
