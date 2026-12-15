import React, { useState } from 'react';
import {
  AlertOctagon,
  AlertTriangle,
  CheckCircle2,
  Cpu,
  Globe,
  Info,
  Link2,
  Lock,
  MessageSquarePlus,
  ShieldAlert,
  ShieldCheck,
  Tag,
  ThumbsDown,
  ThumbsUp,
} from 'lucide-react';
import RiskGauge from './RiskGauge';
import { getApiErrorMessage, historyAPI } from '../services/api';
import { useToast } from '../context/ToastContext';

const PREDICTION_BADGE = {
  Safe: {
    bg: 'bg-emerald-500/15 border-emerald-500/40 text-emerald-300',
    icon: ShieldCheck,
    bar: 'from-emerald-500 to-teal-400',
  },
  Suspicious: {
    bg: 'bg-amber-500/15 border-amber-500/40 text-amber-300',
    icon: AlertTriangle,
    bar: 'from-amber-500 to-orange-400',
  },
  Scam: {
    bg: 'bg-rose-500/15 border-rose-500/40 text-rose-300',
    icon: AlertOctagon,
    bar: 'from-rose-600 to-red-400',
  },
  Phishing: {
    bg: 'bg-rose-500/15 border-rose-500/40 text-rose-300',
    icon: ShieldAlert,
    bar: 'from-rose-600 to-red-400',
  },
};

export default function ScanResultCard({ result, showFeedback = true }) {
  const toast = useToast();
  const [feedbackOpen, setFeedbackOpen] = useState(false);
  const [feedbackText, setFeedbackText] = useState('');
  const [isAccurate, setIsAccurate] = useState(true);
  const [submittingFb, setSubmittingFb] = useState(false);
  const [feedbackSubmitted, setFeedbackSubmitted] = useState(false);

  if (!result) return null;

  const badge = PREDICTION_BADGE[result.prediction] || PREDICTION_BADGE.Suspicious;
  const BadgeIcon = badge.icon;
  const mlProbPct = Math.round((result.ml_probability || 0) * 100);
  const confidencePct = Math.round(result.confidence_score || 0);
  const scanId = result.scan_id || result.id;

  const urlChars = result.details?.url_characteristics;
  const embeddedUrls = result.details?.embedded_urls_analyzed || [];
  const modelBreakdown = result.details?.model_breakdown;

  const handleFeedbackSubmit = async (e) => {
    e.preventDefault();
    if (!feedbackText.trim() || !scanId) return;
    setSubmittingFb(true);
    try {
      await historyAPI.submitFeedback(scanId, {
        feedback: feedbackText.trim(),
        is_accurate: isAccurate,
      });
      setFeedbackSubmitted(true);
      setFeedbackOpen(false);
      toast.success('Feedback saved to help improve detection quality.');
    } catch (err) {
      toast.error(getApiErrorMessage(err));
    } finally {
      setSubmittingFb(false);
    }
  };

  return (
    <div className="space-y-6 animate-[fadeIn_0.3s_ease-out]">
      {/* Primary Verdict + Risk Gauge */}
      <div className="glass-card p-6 sm:p-8 relative overflow-hidden">
        <div className="absolute inset-x-0 top-0 h-1 bg-gradient-to-r from-blue-600 via-cyan-400 to-blue-600 opacity-80" />

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-center">
          {/* Left: Circular Gauge */}
          <div className="lg:col-span-4 flex flex-col items-center justify-center lg:border-r lg:border-slate-800/80 lg:pr-6">
            <RiskGauge score={result.risk_score} level={result.risk_level} />
          </div>

          {/* Right: Prediction, Category, Confidence vs Risk Progress Bars */}
          <div className="lg:col-span-8 space-y-5">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div className="flex items-center gap-3">
                <span
                  className={`inline-flex items-center gap-2 px-4 py-1.5 rounded-xl border text-sm font-bold ${badge.bg}`}
                >
                  <BadgeIcon className="w-4 h-4" />
                  Prediction: {result.prediction}
                </span>
                <span className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-blue-500/10 border border-blue-500/30 text-blue-300 text-xs font-semibold">
                  <Tag className="w-3.5 h-3.5" />
                  {result.category}
                </span>
              </div>
              {scanId && (
                <span className="text-xs font-mono text-slate-500">
                  ID: {scanId.slice(-8)}
                </span>
              )}
            </div>

            <p className="text-sm text-slate-300 leading-relaxed">{result.explanation}</p>

            {/* Metric Progress Bars: Composite Risk vs Model Certainty vs Raw ML Probability */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 pt-1">
              <div className="p-3.5 rounded-xl bg-slate-900/70 border border-slate-800">
                <div className="flex items-center justify-between text-xs mb-1.5">
                  <span className="text-slate-400 font-medium">Raw ML Threat Probability</span>
                  <span className="font-mono font-bold text-cyan-300">{mlProbPct}%</span>
                </div>
                <div className="h-2 w-full bg-slate-800 rounded-full overflow-hidden">
                  <div
                    className={`h-full rounded-full bg-gradient-to-r ${badge.bar} transition-all duration-700`}
                    style={{ width: `${mlProbPct}%` }}
                  />
                </div>
              </div>

              <div className="p-3.5 rounded-xl bg-slate-900/70 border border-slate-800">
                <div className="flex items-center justify-between text-xs mb-1.5">
                  <span className="text-slate-400 font-medium">Model Boundary Certainty</span>
                  <span className="font-mono font-bold text-blue-300">{confidencePct}%</span>
                </div>
                <div className="h-2 w-full bg-slate-800 rounded-full overflow-hidden">
                  <div
                    className="h-full rounded-full bg-gradient-to-r from-blue-500 to-cyan-400 transition-all duration-700"
                    style={{ width: `${confidencePct}%` }}
                  />
                </div>
              </div>
            </div>

            {result.confidence_note && (
              <div className="flex items-start gap-2.5 text-xs text-slate-400 bg-slate-900/50 border border-slate-800/80 rounded-xl p-3">
                <Info className="w-4 h-4 text-cyan-400 shrink-0 mt-0.5" />
                <span>{result.confidence_note}</span>
              </div>
            )}

            {/* Multi-model comparison pills if available */}
            {modelBreakdown && (
              <div className="flex flex-wrap items-center gap-2 text-xs">
                <span className="inline-flex items-center gap-1 text-slate-400 font-medium">
                  <Cpu className="w-3.5 h-3.5 text-cyan-400" /> Models:
                </span>
                <span className="px-2.5 py-1 rounded-lg bg-slate-800/80 text-slate-200 font-mono">
                  LogReg: {Math.round((modelBreakdown.logistic_regression || 0) * 100)}%
                </span>
                {modelBreakdown.naive_bayes != null && (
                  <span className="px-2.5 py-1 rounded-lg bg-slate-800/80 text-slate-300 font-mono">
                    NaiveBayes: {Math.round(modelBreakdown.naive_bayes * 100)}%
                  </span>
                )}
                {modelBreakdown.svm != null && (
                  <span className="px-2.5 py-1 rounded-lg bg-slate-800/80 text-slate-300 font-mono">
                    SVM: {Math.round(modelBreakdown.svm * 100)}%
                  </span>
                )}
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Suspicious Keywords & Threat Signals */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="glass-card p-6 space-y-4">
          <h3 className="text-sm font-semibold text-white uppercase tracking-wider flex items-center gap-2">
            <AlertTriangle className="w-4 h-4 text-amber-400" />
            Detected Threat Indicators
          </h3>
          {result.rule_indicators?.length > 0 ? (
            <ul className="space-y-2.5">
              {result.rule_indicators.map((ind, idx) => (
                <li
                  key={idx}
                  className="flex items-start gap-2.5 text-sm text-slate-300 bg-slate-900/60 border border-slate-800/80 rounded-xl px-3.5 py-2.5"
                >
                  <span className="w-1.5 h-1.5 rounded-full bg-cyan-400 mt-2 shrink-0" />
                  <span>{ind}</span>
                </li>
              ))}
            </ul>
          ) : (
            <p className="text-sm text-slate-400">
              No rule-based threat indicators triggered.
            </p>
          )}

          {result.suspicious_keywords?.length > 0 && (
            <div className="pt-2">
              <p className="text-xs font-semibold uppercase tracking-wider text-slate-400 mb-2">
                Flagged Keywords
              </p>
              <div className="flex flex-wrap gap-2">
                {result.suspicious_keywords.map((kw, idx) => (
                  <span
                    key={idx}
                    className="px-2.5 py-1 rounded-lg text-xs font-mono bg-rose-500/10 border border-rose-500/30 text-rose-300"
                  >
                    {kw}
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Safety Recommendations */}
        <div className="glass-card p-6 space-y-4">
          <h3 className="text-sm font-semibold text-white uppercase tracking-wider flex items-center gap-2">
            <ShieldCheck className="w-4 h-4 text-emerald-400" />
            Safety Recommendations
          </h3>
          <ul className="space-y-2.5">
            {(result.recommendations || []).map((rec, idx) => (
              <li
                key={idx}
                className="flex items-start gap-2.5 text-sm text-slate-300 bg-slate-900/60 border border-slate-800/80 rounded-xl px-3.5 py-2.5"
              >
                <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0 mt-0.5" />
                <span>{rec}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>

      {/* URL Characteristics Matrix (for URL Scanner) */}
      {urlChars && (
        <div className="glass-card p-6 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h3 className="text-sm font-semibold text-white uppercase tracking-wider flex items-center gap-2">
              <Globe className="w-4 h-4 text-cyan-400" />
              Offline URL Lexical &amp; Structural Characteristics
            </h3>
            <span className="inline-flex items-center gap-1.5 text-xs text-emerald-300 bg-emerald-500/10 border border-emerald-500/30 px-2.5 py-1 rounded-lg">
              <Lock className="w-3 h-3" /> Analyzed Offline (Never Visited)
            </span>
          </div>
          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-3">
            {[
              { label: 'HTTPS Protocol', value: urlChars.uses_https ? 'Yes (Encrypted)' : 'No (HTTP)', bad: !urlChars.uses_https },
              { label: 'URL Length', value: `${urlChars.url_length} chars`, bad: urlChars.url_length > 75 },
              { label: 'Dots Count', value: urlChars.num_dots, bad: urlChars.num_dots >= 4 },
              { label: 'Special Chars', value: urlChars.num_special_chars, bad: urlChars.num_special_chars >= 5 },
              { label: 'Subdomains', value: urlChars.num_subdomains, bad: urlChars.num_subdomains >= 2 },
              { label: 'IP Address Host', value: urlChars.has_ip_address ? 'Yes (High Risk)' : 'No', bad: urlChars.has_ip_address },
              { label: 'URL Shortener', value: urlChars.is_shortened_url ? 'Detected' : 'No', bad: urlChars.is_shortened_url },
              { label: 'Suspicious TLD', value: urlChars.has_suspicious_tld ? `.${urlChars.tld} (Risky)` : `.${urlChars.tld || 'N/A'}`, bad: urlChars.has_suspicious_tld },
              { label: 'Registered Domain', value: urlChars.registered_domain || 'N/A', bad: false },
              { label: 'Shannon Entropy', value: urlChars.url_entropy, bad: urlChars.url_entropy > 4.2 },
              {
                label: 'Impersonated Brands',
                value: urlChars.impersonated_brands?.length
                  ? urlChars.impersonated_brands.join(', ')
                  : 'None detected',
                bad: urlChars.impersonated_brands?.length > 0,
              },
            ].map((item, idx) => (
              <div
                key={idx}
                className={`p-3 rounded-xl border ${
                  item.bad
                    ? 'bg-rose-500/10 border-rose-500/30'
                    : 'bg-slate-900/70 border-slate-800'
                }`}
              >
                <p className="text-[11px] text-slate-400 uppercase tracking-wider">{item.label}</p>
                <p
                  className={`text-sm font-semibold mt-1 truncate ${
                    item.bad ? 'text-rose-300' : 'text-slate-100'
                  }`}
                  title={String(item.value)}
                >
                  {String(item.value)}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Embedded URLs Analyzed Offline (Message / Email Scanner) */}
      {embeddedUrls.length > 0 && (
        <div className="glass-card p-6 space-y-3">
          <h3 className="text-sm font-semibold text-white uppercase tracking-wider flex items-center gap-2">
            <Link2 className="w-4 h-4 text-cyan-400" />
            Embedded Links Analyzed Offline ({embeddedUrls.length})
          </h3>
          <div className="space-y-2.5">
            {embeddedUrls.map((u, idx) => (
              <div
                key={idx}
                className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 p-3.5 rounded-xl bg-slate-900/70 border border-slate-800"
              >
                <div className="min-w-0">
                  <p className="text-xs font-mono text-slate-200 break-all">{u.url}</p>
                  {u.reasons?.length > 0 && (
                    <p className="text-xs text-slate-400 mt-1">{u.reasons[0]}</p>
                  )}
                </div>
                <span
                  className={`shrink-0 px-3 py-1 rounded-lg text-xs font-bold border ${
                    u.risk_level === 'High'
                      ? 'bg-rose-500/15 border-rose-500/30 text-rose-300'
                      : u.risk_level === 'Medium'
                      ? 'bg-amber-500/15 border-amber-500/30 text-amber-300'
                      : 'bg-emerald-500/15 border-emerald-500/30 text-emerald-300'
                  }`}
                >
                  {u.prediction} ({u.risk_score}/100)
                </span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Inline Feedback Bar */}
      {showFeedback && scanId && (
        <div className="glass-card p-4">
          {feedbackSubmitted ? (
            <p className="text-sm text-emerald-400 flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4" /> Thank you! Your feedback on this scan has been recorded.
            </p>
          ) : !feedbackOpen ? (
            <div className="flex flex-wrap items-center justify-between gap-3">
              <span className="text-xs text-slate-400">
                Was this AI threat analysis accurate?
              </span>
              <div className="flex items-center gap-2">
                <button
                  type="button"
                  onClick={() => {
                    setIsAccurate(true);
                    setFeedbackText('Prediction and explanation were accurate.');
                    setFeedbackOpen(true);
                  }}
                  className="btn-secondary text-xs py-1.5 px-3"
                >
                  <ThumbsUp className="w-3.5 h-3.5 text-emerald-400" /> Accurate
                </button>
                <button
                  type="button"
                  onClick={() => {
                    setIsAccurate(false);
                    setFeedbackText('');
                    setFeedbackOpen(true);
                  }}
                  className="btn-secondary text-xs py-1.5 px-3"
                >
                  <ThumbsDown className="w-3.5 h-3.5 text-amber-400" /> Needs Review
                </button>
              </div>
            </div>
          ) : (
            <form onSubmit={handleFeedbackSubmit} className="space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-xs font-semibold text-cyan-300 flex items-center gap-1.5">
                  <MessageSquarePlus className="w-4 h-4" /> Share Feedback on Scan Result
                </span>
                <button
                  type="button"
                  onClick={() => setFeedbackOpen(false)}
                  className="text-xs text-slate-400 hover:text-white"
                >
                  Cancel
                </button>
              </div>
              <input
                type="text"
                value={feedbackText}
                onChange={(e) => setFeedbackText(e.target.value)}
                placeholder="Add a brief note about this classification..."
                className="cyber-input py-2"
                required
              />
              <button type="submit" disabled={submittingFb} className="btn-primary text-xs py-2">
                {submittingFb ? 'Submitting...' : 'Submit Feedback'}
              </button>
            </form>
          )}
        </div>
      )}
    </div>
  );
}
