import React, { useEffect, useState } from 'react';
import { Eraser, MessageSquareWarning, ScanSearch, Sparkles } from 'lucide-react';
import { getApiErrorMessage, scanAPI } from '../services/api';
import { useToast } from '../context/ToastContext';
import ScanResultCard from '../components/ScanResultCard';

export default function MessageScannerPage() {
  const toast = useToast();
  const [message, setMessage] = useState('');
  const [examples, setExamples] = useState([]);
  const [scanning, setScanning] = useState(false);
  const [result, setResult] = useState(null);

  useEffect(() => {
    scanAPI
      .getExamples()
      .then(({ data }) => setExamples(data.messages || []))
      .catch(() => {});
  }, []);

  const handleAnalyze = async (e) => {
    e.preventDefault();
    if (message.trim().length < 3) {
      toast.warning('Please paste a message of at least 3 characters.');
      return;
    }
    setScanning(true);
    setResult(null);
    try {
      const { data } = await scanAPI.scanMessage(message.trim());
      setResult(data);
      toast.success(`Analysis complete: ${data.prediction} (Risk Score: ${data.risk_score}/100)`);
    } catch (err) {
      toast.error(getApiErrorMessage(err));
    } finally {
      setScanning(false);
    }
  };

  const handleClear = () => {
    setMessage('');
    setResult(null);
  };

  return (
    <div className="space-y-6">
      <div className="glass-card p-6 sm:p-8 space-y-5">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <h2 className="text-xl font-bold text-white flex items-center gap-2.5">
              <MessageSquareWarning className="w-6 h-6 text-cyan-400" />
              Scam Message Scanner
            </h2>
            <p className="text-sm text-slate-400 mt-1">
              Paste SMS, WhatsApp messages, Telegram alerts, or suspicious text for real-time NLP + ML classification.
            </p>
          </div>
          <span className="text-xs font-mono px-3 py-1.5 rounded-lg bg-blue-500/10 border border-blue-500/30 text-blue-300 self-start">
            TF-IDF + Logistic Regression + Offline URL Check
          </span>
        </div>

        {/* Example Test Messages */}
        {examples.length > 0 && (
          <div className="space-y-2">
            <p className="text-xs font-semibold uppercase tracking-wider text-slate-400 flex items-center gap-1.5">
              <Sparkles className="w-3.5 h-3.5 text-cyan-400" /> Quick Test Examples (Indian &amp; Global Context)
            </p>
            <div className="flex flex-wrap gap-2">
              {examples.map((ex, idx) => (
                <button
                  key={idx}
                  type="button"
                  onClick={() => {
                    setMessage(ex.text);
                    setResult(null);
                  }}
                  className={`px-3 py-1.5 rounded-lg text-xs font-medium border transition-all ${
                    ex.type === 'scam'
                      ? 'bg-rose-500/10 border-rose-500/30 text-rose-200 hover:bg-rose-500/20'
                      : 'bg-emerald-500/10 border-emerald-500/30 text-emerald-200 hover:bg-emerald-500/20'
                  }`}
                >
                  {ex.label}
                </button>
              ))}
            </div>
          </div>
        )}

        <form onSubmit={handleAnalyze} className="space-y-4">
          <div>
            <textarea
              rows={6}
              value={message}
              onChange={(e) => setMessage(e.target.value)}
              placeholder="Paste suspicious SMS, WhatsApp forward, UPI cashback claim, KYC alert, or job offer message here..."
              className="cyber-input resize-y font-normal leading-relaxed"
              required
            />
            <div className="flex justify-between text-xs text-slate-500 mt-1.5">
              <span>All embedded URLs are evaluated offline and never visited.</span>
              <span>{message.length} / 10,000 chars</span>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <button type="submit" disabled={scanning} className="btn-primary px-6 py-3">
              {scanning ? (
                <>
                  <span className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                  Running NLP &amp; Risk Engine...
                </>
              ) : (
                <>
                  <ScanSearch className="w-4 h-4" /> Analyze Message
                </>
              )}
            </button>
            <button
              type="button"
              onClick={handleClear}
              disabled={scanning || (!message && !result)}
              className="btn-secondary py-3"
            >
              <Eraser className="w-4 h-4" /> Clear
            </button>
          </div>
        </form>
      </div>

      {scanning && (
        <div className="glass-card p-8 flex flex-col items-center justify-center gap-3 text-center">
          <div className="w-12 h-12 rounded-full border-2 border-cyan-500/30 border-t-cyan-400 animate-spin" />
          <p className="text-sm font-semibold text-white">Preprocessing text &amp; evaluating ML probabilities...</p>
          <p className="text-xs text-slate-400">
            Extracting TF-IDF vectors, suspicious keywords, scam category, and embedded links
          </p>
        </div>
      )}

      {result && <ScanResultCard result={result} />}
    </div>
  );
}
