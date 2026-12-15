import React, { useEffect, useState } from 'react';
import { Eraser, Lock, Mail, ScanSearch, Sparkles } from 'lucide-react';
import { getApiErrorMessage, scanAPI } from '../services/api';
import { useToast } from '../context/ToastContext';
import ScanResultCard from '../components/ScanResultCard';

export default function EmailScannerPage() {
  const toast = useToast();
  const [senderEmail, setSenderEmail] = useState('');
  const [subject, setSubject] = useState('');
  const [body, setBody] = useState('');
  const [examples, setExamples] = useState([]);
  const [scanning, setScanning] = useState(false);
  const [result, setResult] = useState(null);

  useEffect(() => {
    scanAPI
      .getExamples()
      .then(({ data }) => setExamples(data.emails || []))
      .catch(() => {});
  }, []);

  const handleAnalyze = async (e) => {
    e.preventDefault();
    if (!senderEmail.includes('@') || !subject.trim() || body.trim().length < 5) {
      toast.warning('Please enter a valid sender email, subject, and email body.');
      return;
    }
    setScanning(true);
    setResult(null);
    try {
      const { data } = await scanAPI.scanEmail({
        sender_email: senderEmail.trim(),
        subject: subject.trim(),
        body: body.trim(),
      });
      setResult(data);
      toast.success(`Email scan complete: ${data.prediction} (Risk Score: ${data.risk_score}/100)`);
    } catch (err) {
      toast.error(getApiErrorMessage(err));
    } finally {
      setScanning(false);
    }
  };

  const handleClear = () => {
    setSenderEmail('');
    setSubject('');
    setBody('');
    setResult(null);
  };

  return (
    <div className="space-y-6">
      <div className="glass-card p-6 sm:p-8 space-y-5">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <h2 className="text-xl font-bold text-white flex items-center gap-2.5">
              <Mail className="w-6 h-6 text-blue-400" />
              Email Phishing Scanner
            </h2>
            <p className="text-sm text-slate-400 mt-1">
              Detect spoofed senders, urgent account verification lures, OTP/password harvesting, and malicious links.
            </p>
          </div>
          <span className="inline-flex items-center gap-1.5 text-xs px-3 py-1.5 rounded-lg bg-emerald-500/10 border border-emerald-500/30 text-emerald-300 self-start">
            <Lock className="w-3.5 h-3.5" /> Safe Offline Inspection (No Links Opened)
          </span>
        </div>

        {examples.length > 0 && (
          <div className="space-y-2">
            <p className="text-xs font-semibold uppercase tracking-wider text-slate-400 flex items-center gap-1.5">
              <Sparkles className="w-3.5 h-3.5 text-cyan-400" /> Load Example Email
            </p>
            <div className="flex flex-wrap gap-2">
              {examples.map((ex, idx) => (
                <button
                  key={idx}
                  type="button"
                  onClick={() => {
                    setSenderEmail(ex.sender_email);
                    setSubject(ex.subject);
                    setBody(ex.body);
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

        <form onSubmit={handleAnalyze} className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1.5">
                Sender Email Address
              </label>
              <input
                type="email"
                value={senderEmail}
                onChange={(e) => setSenderEmail(e.target.value)}
                placeholder="e.g., sbi.kyc.helpdesk@gmail.com"
                className="cyber-input"
                required
              />
            </div>
            <div>
              <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1.5">
                Email Subject
              </label>
              <input
                type="text"
                value={subject}
                onChange={(e) => setSubject(e.target.value)}
                placeholder="e.g., URGENT: Your account will be suspended"
                className="cyber-input"
                required
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1.5">
              Email Body Content
            </label>
            <textarea
              rows={6}
              value={body}
              onChange={(e) => setBody(e.target.value)}
              placeholder="Paste the full email text here. ScamShield AI will never auto-open links or download attachments."
              className="cyber-input resize-y"
              required
            />
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <button type="submit" disabled={scanning} className="btn-primary px-6 py-3">
              {scanning ? (
                <>
                  <span className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                  Analyzing Email...
                </>
              ) : (
                <>
                  <ScanSearch className="w-4 h-4" /> Analyze Email
                </>
              )}
            </button>
            <button
              type="button"
              onClick={handleClear}
              disabled={scanning}
              className="btn-secondary py-3"
            >
              <Eraser className="w-4 h-4" /> Clear
            </button>
          </div>
        </form>
      </div>

      {result && <ScanResultCard result={result} />}
    </div>
  );
}
