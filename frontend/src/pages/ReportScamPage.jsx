import React, { useEffect, useState } from 'react';
import { CheckCircle2, Clock, Flag, Send, ShieldAlert } from 'lucide-react';
import { getApiErrorMessage, reportsAPI } from '../services/api';
import { useToast } from '../context/ToastContext';

const SCAM_TYPES = [
  'KYC Update Scam',
  'UPI Payment Fraud',
  'Banking Fraud',
  'OTP Theft',
  'Fake Job Offers',
  'Lottery and Prize Scams',
  'Investment Scams',
  'Phishing Attacks',
  'Fake Customer Support',
  'Delivery and Courier Scams',
  'Other',
];

const STATUS_BADGE = {
  Pending: 'bg-amber-500/15 border-amber-500/30 text-amber-300',
  'Under Review': 'bg-blue-500/15 border-blue-500/30 text-blue-300',
  'Verified Scam': 'bg-rose-500/15 border-rose-500/30 text-rose-300',
  Rejected: 'bg-slate-700/50 border-slate-600 text-slate-300',
};

export default function ReportScamPage() {
  const toast = useToast();
  const [form, setForm] = useState({
    scam_type: 'KYC Update Scam',
    message: '',
    suspicious_url: '',
    description: '',
    additional_details: '',
  });
  const [submitting, setSubmitting] = useState(false);
  const [myReports, setMyReports] = useState([]);
  const [loadingList, setLoadingList] = useState(true);

  const loadReports = async () => {
    setLoadingList(true);
    try {
      const { data } = await reportsAPI.listMine();
      setMyReports(data || []);
    } catch {
      // silent
    } finally {
      setLoadingList(false);
    }
  };

  useEffect(() => {
    loadReports();
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (form.message.trim().length < 5 || form.description.trim().length < 5) {
      toast.warning('Please enter both the suspicious message and a brief description.');
      return;
    }
    setSubmitting(true);
    try {
      await reportsAPI.create({
        scam_type: form.scam_type,
        message: form.message.trim(),
        suspicious_url: form.suspicious_url.trim() || null,
        description: form.description.trim(),
        additional_details: form.additional_details.trim() || null,
      });
      toast.success('Scam report submitted for administrator review. Thank you!');
      setForm({
        scam_type: 'KYC Update Scam',
        message: '',
        suspicious_url: '',
        description: '',
        additional_details: '',
      });
      loadReports();
    } catch (err) {
      toast.error(getApiErrorMessage(err));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
      {/* Submission Form */}
      <div className="lg:col-span-7 glass-card p-6 sm:p-8 space-y-5">
        <div>
          <h2 className="text-xl font-bold text-white flex items-center gap-2.5">
            <Flag className="w-6 h-6 text-rose-400" />
            Report a Scam or Phishing Attempt
          </h2>
          <p className="text-sm text-slate-400 mt-1">
            Help protect the community by reporting suspicious SMS, WhatsApp messages, emails, or malicious URLs for admin verification.
          </p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1.5">
              Scam Type
            </label>
            <select
              value={form.scam_type}
              onChange={(e) => setForm({ ...form, scam_type: e.target.value })}
              className="cyber-input"
            >
              {SCAM_TYPES.map((type) => (
                <option key={type} value={type}>
                  {type}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1.5">
              Suspicious Message / Content
            </label>
            <textarea
              rows={4}
              value={form.message}
              onChange={(e) => setForm({ ...form, message: e.target.value })}
              placeholder="Paste the exact fraudulent SMS, email, or WhatsApp text..."
              className="cyber-input resize-y"
              required
            />
          </div>

          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1.5">
              Suspicious URL (Optional)
            </label>
            <input
              type="text"
              value={form.suspicious_url}
              onChange={(e) => setForm({ ...form, suspicious_url: e.target.value })}
              placeholder="e.g., http://sbi-kyc-update.verify-now.xyz/login"
              className="cyber-input font-mono text-xs"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1.5">
              Incident Description
            </label>
            <textarea
              rows={3}
              value={form.description}
              onChange={(e) => setForm({ ...form, description: e.target.value })}
              placeholder="Describe how you received it (SMS, WhatsApp, email, call) and what the scammer asked..."
              className="cyber-input resize-y"
              required
            />
          </div>

          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1.5">
              Additional Details (Optional)
            </label>
            <input
              type="text"
              value={form.additional_details}
              onChange={(e) => setForm({ ...form, additional_details: e.target.value })}
              placeholder="e.g., Sender phone number, UPI ID, or bank impersonated"
              className="cyber-input"
            />
          </div>

          <button type="submit" disabled={submitting} className="btn-primary w-full py-3">
            <Send className="w-4 h-4" />
            {submitting ? 'Submitting Report...' : 'Submit Scam Report'}
          </button>
        </form>
      </div>

      {/* User's Submitted Reports List */}
      <div className="lg:col-span-5 glass-card p-6 space-y-4 h-fit">
        <div className="flex items-center justify-between">
          <h3 className="text-base font-bold text-white flex items-center gap-2">
            <ShieldAlert className="w-5 h-5 text-cyan-400" />
            Your Submitted Reports
          </h3>
          <span className="text-xs font-mono text-slate-400">{myReports.length} total</span>
        </div>

        {loadingList ? (
          <div className="space-y-3 animate-pulse">
            <div className="h-20 bg-slate-800/60 rounded-xl" />
            <div className="h-20 bg-slate-800/60 rounded-xl" />
          </div>
        ) : myReports.length === 0 ? (
          <div className="py-10 text-center text-slate-500 text-sm border border-dashed border-slate-800 rounded-xl">
            No scam reports submitted yet.
          </div>
        ) : (
          <div className="space-y-3 max-h-[600px] overflow-y-auto pr-1">
            {myReports.map((rep) => (
              <div
                key={rep.id}
                className="p-4 rounded-xl bg-slate-900/70 border border-slate-800 space-y-2"
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="text-xs font-bold text-cyan-300">{rep.scam_type}</span>
                  <span
                    className={`px-2 py-0.5 rounded-md text-[11px] font-semibold border ${
                      STATUS_BADGE[rep.status] || STATUS_BADGE.Pending
                    }`}
                  >
                    {rep.status}
                  </span>
                </div>
                <p className="text-xs text-slate-300 line-clamp-2">{rep.message}</p>
                {rep.admin_notes && (
                  <p className="text-[11px] text-emerald-300 bg-emerald-500/10 border border-emerald-500/20 rounded-lg px-2.5 py-1.5 flex items-start gap-1.5">
                    <CheckCircle2 className="w-3.5 h-3.5 shrink-0 mt-0.5" />
                    <span>Admin Note: {rep.admin_notes}</span>
                  </p>
                )}
                <p className="text-[11px] text-slate-500 flex items-center gap-1">
                  <Clock className="w-3 h-3" /> {new Date(rep.created_at).toLocaleString()}
                </p>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
