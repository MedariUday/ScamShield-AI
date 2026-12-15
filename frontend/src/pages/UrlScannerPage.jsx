import React, { useEffect, useState } from 'react';
import { Eraser, Globe, Link2, Lock, ScanSearch, Sparkles } from 'lucide-react';
import { getApiErrorMessage, scanAPI } from '../services/api';
import { useToast } from '../context/ToastContext';
import ScanResultCard from '../components/ScanResultCard';

export default function UrlScannerPage() {
  const toast = useToast();
  const [url, setUrl] = useState('');
  const [examples, setExamples] = useState([]);
  const [scanning, setScanning] = useState(false);
  const [result, setResult] = useState(null);

  useEffect(() => {
    scanAPI
      .getExamples()
      .then(({ data }) => setExamples(data.urls || []))
      .catch(() => {});
  }, []);

  const handleScan = async (e) => {
    e.preventDefault();
    const trimmed = url.trim();
    if (trimmed.length < 4 || !trimmed.includes('.') || /\s/.test(trimmed)) {
      toast.warning('Please enter a valid URL (e.g., https://example.com).');
      return;
    }
    setScanning(true);
    setResult(null);
    try {
      const { data } = await scanAPI.scanUrl(trimmed);
      setResult(data);
      toast.success(`URL scan complete: ${data.prediction} (Risk Score: ${data.risk_score}/100)`);
    } catch (err) {
      toast.error(getApiErrorMessage(err));
    } finally {
      setScanning(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="glass-card p-6 sm:p-8 space-y-5">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <h2 className="text-xl font-bold text-white flex items-center gap-2.5">
              <Link2 className="w-6 h-6 text-cyan-400" />
              Malicious URL Scanner
            </h2>
            <p className="text-sm text-slate-400 mt-1">
              Extracts 24 lexical &amp; structural URL features and evaluates phishing risk with our trained Random Forest model.
            </p>
          </div>
          <span className="inline-flex items-center gap-1.5 text-xs px-3 py-1.5 rounded-lg bg-emerald-500/10 border border-emerald-500/30 text-emerald-300 self-start">
            <Lock className="w-3.5 h-3.5" /> 100% Offline Feature Extraction
          </span>
        </div>

        {examples.length > 0 && (
          <div className="space-y-2">
            <p className="text-xs font-semibold uppercase tracking-wider text-slate-400 flex items-center gap-1.5">
              <Sparkles className="w-3.5 h-3.5 text-cyan-400" /> Test Sample URLs
            </p>
            <div className="flex flex-wrap gap-2">
              {examples.map((ex, idx) => (
                <button
                  key={idx}
                  type="button"
                  onClick={() => {
                    setUrl(ex.url);
                    setResult(null);
                  }}
                  className="px-3 py-1.5 rounded-lg text-xs font-medium bg-slate-800/80 border border-slate-700 text-slate-200 hover:border-cyan-500/40 hover:text-cyan-200 transition-all"
                >
                  {ex.label}
                </button>
              ))}
            </div>
          </div>
        )}

        <form onSubmit={handleScan} className="space-y-4">
          <div className="flex flex-col sm:flex-row gap-3">
            <div className="relative flex-1">
              <Globe className="w-4 h-4 text-slate-500 absolute left-3.5 top-1/2 -translate-y-1/2" />
              <input
                type="text"
                value={url}
                onChange={(e) => setUrl(e.target.value)}
                placeholder="https://example.com or suspicious link to analyze offline..."
                className="cyber-input pl-10 font-mono text-xs sm:text-sm"
                required
              />
            </div>
            <button type="submit" disabled={scanning} className="btn-primary px-6 py-3 shrink-0">
              {scanning ? (
                <>
                  <span className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                  Scanning...
                </>
              ) : (
                <>
                  <ScanSearch className="w-4 h-4" /> Scan URL
                </>
              )}
            </button>
            <button
              type="button"
              onClick={() => {
                setUrl('');
                setResult(null);
              }}
              className="btn-secondary py-3 shrink-0"
            >
              <Eraser className="w-4 h-4" /> Clear
            </button>
          </div>
          <p className="text-xs text-slate-500">
            Security Guarantee: ScamShield AI inspects URL length, dots, special characters, IP hostnames, HTTPS, subdomains, shorteners, entropy, and brand lookalikes strictly offline — never sending HTTP requests to the scanned URL.
          </p>
        </form>
      </div>

      {result && <ScanResultCard result={result} />}
    </div>
  );
}
