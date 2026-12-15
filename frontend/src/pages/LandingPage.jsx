import React from 'react';
import { Link, Navigate } from 'react-router-dom';
import {
  ArrowRight,
  BarChart3,
  Cpu,
  Link2,
  Lock,
  Mail,
  MessageSquareWarning,
  ShieldCheck,
} from 'lucide-react';
import Logo from '../components/Logo';
import { useAuth } from '../context/AuthContext';

const FEATURES = [
  {
    icon: MessageSquareWarning,
    title: 'SMS & WhatsApp Scam Detection',
    desc: 'Detects Indian & global UPI, KYC, OTP, fake job, and lottery scams using TF-IDF + Logistic Regression.',
  },
  {
    icon: Mail,
    title: 'Email Phishing Analysis',
    desc: 'Inspects sender domain spoofing, urgent credential lures, and embedded links without ever opening attachments.',
  },
  {
    icon: Link2,
    title: '100% Offline Malicious URL Scanner',
    desc: 'Random Forest classifier across 24 lexical features detects phishing domains, IP hosts, and brand lookalikes safely.',
  },
  {
    icon: BarChart3,
    title: 'Live Threat Analytics Dashboard',
    desc: 'Real-time MongoDB-backed charts tracking risk distributions, daily scan volume, and scam category trends.',
  },
  {
    icon: Cpu,
    title: 'Explainable AI Risk Engine',
    desc: 'Separates raw ML probability from composite 0–100 risk scoring with keyword highlights and safety guidance.',
  },
  {
    icon: Lock,
    title: 'Enterprise RBAC & Admin Console',
    desc: 'JWT authentication, bcrypt password security, community scam reporting, and dedicated admin moderation.',
  },
];

export default function LandingPage() {
  const { isAuthenticated } = useAuth();
  if (isAuthenticated) {
    return <Navigate to="/dashboard" replace />;
  }

  return (
    <div className="min-h-screen flex flex-col">
      <header className="border-b border-slate-800/80 bg-[#050814]/80 backdrop-blur-xl sticky top-0 z-30">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
          <Logo size="md" />
          <div className="flex items-center gap-3">
            <Link to="/login" className="btn-secondary py-2 px-4 text-xs sm:text-sm">
              Sign In
            </Link>
            <Link to="/register" className="btn-primary py-2 px-4 text-xs sm:text-sm">
              Get Started <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
        </div>
      </header>

      <main className="flex-1">
        <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-16 pb-20 text-center">
          <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-cyan-500/10 border border-cyan-500/30 text-cyan-300 text-xs font-semibold mb-6">
            <ShieldCheck className="w-4 h-4" />
            AI-Powered Cybersecurity Threat Detection Platform
          </div>
          <h1 className="text-4xl sm:text-6xl font-extrabold tracking-tight text-white max-w-4xl mx-auto leading-tight">
            Detect Online Scams, Phishing &amp;{' '}
            <span className="bg-gradient-to-r from-blue-400 via-cyan-300 to-blue-500 bg-clip-text text-transparent">
              Malicious URLs
            </span>{' '}
            in Seconds
          </h1>
          <p className="mt-6 text-base sm:text-lg text-slate-400 max-w-2xl mx-auto leading-relaxed">
            ScamShield AI combines NLP machine learning models, offline URL structural analysis,
            and explainable risk scoring to protect against UPI fraud, KYC scams, phishing emails,
            and malicious links.
          </p>
          <div className="mt-9 flex flex-wrap items-center justify-center gap-4">
            <Link to="/register" className="btn-primary px-7 py-3.5 text-base">
              Launch Threat Scanner <ArrowRight className="w-4 h-4" />
            </Link>
            <Link to="/login" className="btn-secondary px-7 py-3.5 text-base">
              Sign In to Dashboard
            </Link>
          </div>
        </section>

        <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pb-24">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {FEATURES.map((f, i) => {
              const Icon = f.icon;
              return (
                <div key={i} className="glass-card-hover p-6 space-y-3">
                  <div className="w-11 h-11 rounded-xl bg-gradient-to-br from-blue-600/25 to-cyan-500/20 border border-cyan-500/30 flex items-center justify-center text-cyan-300">
                    <Icon className="w-5 h-5" />
                  </div>
                  <h3 className="text-base font-bold text-white">{f.title}</h3>
                  <p className="text-sm text-slate-400 leading-relaxed">{f.desc}</p>
                </div>
              );
            })}
          </div>
        </section>
      </main>

      <footer className="border-t border-slate-800/80 py-6 text-center text-xs text-slate-500">
        ScamShield AI — B.Tech Final-Year Major Project • Built with React, FastAPI, MongoDB &amp; Scikit-learn
      </footer>
    </div>
  );
}
