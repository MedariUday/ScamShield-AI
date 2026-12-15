import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Activity,
  AlertOctagon,
  ArrowRight,
  Link2,
  Mail,
  MessageSquareWarning,
  RefreshCw,
  ShieldAlert,
  ShieldCheck,
} from 'lucide-react';
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { dashboardAPI, getApiErrorMessage } from '../services/api';
import { useAuth } from '../context/AuthContext';
import { useToast } from '../context/ToastContext';
import { SkeletonCard, SkeletonChart, SkeletonTable } from '../components/Skeleton';

const RISK_COLORS = {
  Low: '#10B981',
  Medium: '#F59E0B',
  High: '#F43F5E',
};

const CUSTOM_TOOLTIP_STYLE = {
  backgroundColor: '#0F172A',
  border: '1px solid #334155',
  borderRadius: '12px',
  color: '#F1F5F9',
  fontSize: '12px',
};

export default function DashboardPage() {
  const { user } = useAuth();
  const toast = useToast();
  const [stats, setStats] = useState(null);
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

  const loadDashboard = async (isRefresh = false) => {
    if (isRefresh) setRefreshing(true);
    else setLoading(true);
    try {
      const [statsRes, analyticsRes] = await Promise.all([
        dashboardAPI.getStats(),
        dashboardAPI.getAnalytics(),
      ]);
      setStats(statsRes.data);
      setAnalytics(analyticsRes.data);
    } catch (err) {
      toast.error(getApiErrorMessage(err, 'Failed to load dashboard data.'));
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  useEffect(() => {
    loadDashboard();
  }, []);

  if (loading) {
    return (
      <div className="space-y-6">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
          <SkeletonCard />
          <SkeletonCard />
          <SkeletonCard />
          <SkeletonCard />
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2">
            <SkeletonChart />
          </div>
          <SkeletonChart />
        </div>
        <SkeletonTable rows={5} />
      </div>
    );
  }

  const statCards = [
    {
      label: 'Total Scans',
      value: stats?.total_scans ?? 0,
      sub: `Avg Risk Score: ${stats?.average_risk_score ?? 0}/100`,
      icon: Activity,
      accent: 'from-blue-600/20 to-cyan-500/10 border-blue-500/30 text-blue-400',
    },
    {
      label: 'Scams Detected',
      value: stats?.scams_detected ?? 0,
      sub: `${stats?.suspicious_count ?? 0} medium-risk suspicious`,
      icon: AlertOctagon,
      accent: 'from-rose-600/20 to-red-500/10 border-rose-500/30 text-rose-400',
    },
    {
      label: 'Safe Messages',
      value: stats?.safe_messages ?? 0,
      sub: 'Verified low-risk content',
      icon: ShieldCheck,
      accent: 'from-emerald-600/20 to-teal-500/10 border-emerald-500/30 text-emerald-400',
    },
    {
      label: 'Suspicious URLs',
      value: stats?.suspicious_urls ?? 0,
      sub: 'Offline lexical + RF detections',
      icon: ShieldAlert,
      accent: 'from-amber-600/20 to-orange-500/10 border-amber-500/30 text-amber-400',
    },
  ];

  const hasRiskData = (analytics?.risk_distribution || []).some((d) => d.value > 0);
  const categoryData = analytics?.category_distribution || [];
  const dailyData = analytics?.daily_activity || [];
  const typeOverview = analytics?.scan_type_overview || [];
  const recentScans = analytics?.recent_scans || [];

  return (
    <div className="space-y-6">
      {/* Welcome Banner + Quick Scanner Shortcuts */}
      <div className="glass-card p-6 flex flex-col md:flex-row md:items-center justify-between gap-4 relative overflow-hidden">
        <div className="absolute right-0 top-0 w-72 h-72 bg-cyan-500/10 rounded-full blur-3xl pointer-events-none" />
        <div>
          <p className="text-xs font-semibold uppercase tracking-widest text-cyan-400">
            Security Operations Overview
          </p>
          <h2 className="text-xl sm:text-2xl font-bold text-white mt-1">
            Welcome back, {user?.full_name}
          </h2>
          <p className="text-sm text-slate-400 mt-1">
            Live threat telemetry aggregated directly from your MongoDB scan records.
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2.5">
          <Link to="/scan/message" className="btn-secondary text-xs">
            <MessageSquareWarning className="w-4 h-4 text-cyan-400" /> Scan SMS
          </Link>
          <Link to="/scan/email" className="btn-secondary text-xs">
            <Mail className="w-4 h-4 text-blue-400" /> Scan Email
          </Link>
          <Link to="/scan/url" className="btn-primary text-xs">
            <Link2 className="w-4 h-4" /> Scan URL
          </Link>
          <button
            type="button"
            onClick={() => loadDashboard(true)}
            disabled={refreshing}
            className="btn-secondary p-2.5"
            title="Refresh live analytics"
          >
            <RefreshCw className={`w-4 h-4 ${refreshing ? 'animate-spin' : ''}`} />
          </button>
        </div>
      </div>

      {/* 4 Live Statistics Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
        {statCards.map((card, idx) => {
          const Icon = card.icon;
          return (
            <div key={idx} className="glass-card-hover p-5">
              <div className="flex items-center justify-between mb-3">
                <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">
                  {card.label}
                </span>
                <div
                  className={`w-10 h-10 rounded-xl bg-gradient-to-br border flex items-center justify-center ${card.accent}`}
                >
                  <Icon className="w-5 h-5" />
                </div>
              </div>
              <p className="text-3xl font-extrabold font-mono text-white">{card.value}</p>
              <p className="text-xs text-slate-400 mt-1.5">{card.sub}</p>
            </div>
          );
        })}
      </div>

      {/* Charts Row 1: Daily Scan Activity + Risk Distribution */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 glass-card p-6">
          <div className="mb-4">
            <h3 className="text-base font-bold text-white">Daily Scan Activity (Last 14 Days)</h3>
            <p className="text-xs text-slate-400">Total scans vs detected high-risk scams per day</p>
          </div>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={dailyData} margin={{ top: 10, right: 15, left: -15, bottom: 0 }}>
                <defs>
                  <linearGradient id="gradTotal" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#3B82F6" stopOpacity={0.45} />
                    <stop offset="95%" stopColor="#3B82F6" stopOpacity={0} />
                  </linearGradient>
                  <linearGradient id="gradScam" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#F43F5E" stopOpacity={0.45} />
                    <stop offset="95%" stopColor="#F43F5E" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#1E293B" />
                <XAxis dataKey="date" stroke="#64748B" fontSize={11} />
                <YAxis allowDecimals={false} stroke="#64748B" fontSize={11} />
                <Tooltip contentStyle={CUSTOM_TOOLTIP_STYLE} />
                <Legend wrapperStyle={{ fontSize: '12px' }} />
                <Area
                  type="monotone"
                  dataKey="total"
                  name="Total Scans"
                  stroke="#3B82F6"
                  strokeWidth={2.5}
                  fill="url(#gradTotal)"
                />
                <Area
                  type="monotone"
                  dataKey="scams"
                  name="Scams Detected"
                  stroke="#F43F5E"
                  strokeWidth={2.5}
                  fill="url(#gradScam)"
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="glass-card p-6 flex flex-col">
          <div className="mb-4">
            <h3 className="text-base font-bold text-white">Risk Distribution</h3>
            <p className="text-xs text-slate-400">Breakdown by Low, Medium, and High risk</p>
          </div>
          {hasRiskData ? (
            <div className="h-72 flex-1">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={analytics.risk_distribution}
                    dataKey="value"
                    nameKey="name"
                    cx="50%"
                    cy="48%"
                    innerRadius={56}
                    outerRadius={86}
                    paddingAngle={4}
                  >
                    {analytics.risk_distribution.map((entry, idx) => (
                      <Cell key={idx} fill={RISK_COLORS[entry.level] || '#3B82F6'} />
                    ))}
                  </Pie>
                  <Tooltip contentStyle={CUSTOM_TOOLTIP_STYLE} />
                  <Legend wrapperStyle={{ fontSize: '12px' }} />
                </PieChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <div className="flex-1 flex flex-col items-center justify-center text-center py-10 text-slate-500 text-sm">
              <ShieldCheck className="w-10 h-10 mb-2 text-slate-700" />
              No scans yet. Run a scan to view risk distribution.
            </div>
          )}
        </div>
      </div>

      {/* Charts Row 2: Scam Detection Overview + Scam Category Distribution */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="glass-card p-6">
          <div className="mb-4">
            <h3 className="text-base font-bold text-white">Scam Detection Overview</h3>
            <p className="text-xs text-slate-400">Safe vs threat counts across Message, Email, and URL channels</p>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={typeOverview} margin={{ top: 10, right: 15, left: -15, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1E293B" />
                <XAxis dataKey="type" stroke="#64748B" fontSize={12} />
                <YAxis allowDecimals={false} stroke="#64748B" fontSize={11} />
                <Tooltip contentStyle={CUSTOM_TOOLTIP_STYLE} />
                <Legend wrapperStyle={{ fontSize: '12px' }} />
                <Bar dataKey="safe" name="Safe" fill="#10B981" radius={[6, 6, 0, 0]} />
                <Bar dataKey="threats" name="Suspicious / Scam" fill="#F43F5E" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="glass-card p-6">
          <div className="mb-4">
            <h3 className="text-base font-bold text-white">Scam Category Distribution</h3>
            <p className="text-xs text-slate-400">Most frequently identified threat categories in your scans</p>
          </div>
          {categoryData.length > 0 ? (
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart
                  data={categoryData}
                  layout="vertical"
                  margin={{ top: 5, right: 20, left: 20, bottom: 5 }}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="#1E293B" />
                  <XAxis type="number" allowDecimals={false} stroke="#64748B" fontSize={11} />
                  <YAxis
                    type="category"
                    dataKey="category"
                    stroke="#94A3B8"
                    fontSize={11}
                    width={135}
                  />
                  <Tooltip contentStyle={CUSTOM_TOOLTIP_STYLE} />
                  <Bar dataKey="count" name="Detections" fill="#06B6D4" radius={[0, 6, 6, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <div className="h-64 flex flex-col items-center justify-center text-center text-slate-500 text-sm">
              <AlertOctagon className="w-10 h-10 mb-2 text-slate-700" />
              No scam categories recorded yet.
            </div>
          )}
        </div>
      </div>

      {/* Recent Scan History Table */}
      <div className="glass-card p-6">
        <div className="flex items-center justify-between mb-4">
          <div>
            <h3 className="text-base font-bold text-white">Recent Scan History</h3>
            <p className="text-xs text-slate-400">Your latest threat evaluations stored in MongoDB</p>
          </div>
          <Link
            to="/history"
            className="text-xs font-semibold text-cyan-400 hover:text-cyan-300 flex items-center gap-1"
          >
            View All <ArrowRight className="w-3.5 h-3.5" />
          </Link>
        </div>

        {recentScans.length === 0 ? (
          <div className="text-center py-12 border border-dashed border-slate-800 rounded-xl space-y-3">
            <p className="text-slate-400 text-sm">You haven&apos;t performed any threat scans yet.</p>
            <Link to="/scan/message" className="btn-primary text-xs">
              Run Your First AI Scan <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="border-b border-slate-800 text-[11px] uppercase tracking-wider text-slate-400">
                  <th className="py-3 pr-4">Type</th>
                  <th className="py-3 pr-4">Content Preview</th>
                  <th className="py-3 pr-4">Category</th>
                  <th className="py-3 pr-4">Prediction</th>
                  <th className="py-3 pr-4">Risk Score</th>
                  <th className="py-3">Date</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60 text-sm">
                {recentScans.map((scan) => (
                  <tr key={scan.id} className="hover:bg-slate-800/30 transition-colors">
                    <td className="py-3.5 pr-4">
                      <span className="px-2.5 py-1 rounded-lg bg-slate-800 text-slate-200 text-xs font-semibold uppercase">
                        {scan.scan_type}
                      </span>
                    </td>
                    <td className="py-3.5 pr-4 max-w-xs truncate text-slate-300">
                      {scan.scanned_content_preview}
                    </td>
                    <td className="py-3.5 pr-4 text-xs text-slate-400">{scan.category}</td>
                    <td className="py-3.5 pr-4">
                      <span
                        className={`px-2.5 py-1 rounded-lg text-xs font-bold border ${
                          scan.risk_level === 'High'
                            ? 'bg-rose-500/15 border-rose-500/30 text-rose-300'
                            : scan.risk_level === 'Medium'
                            ? 'bg-amber-500/15 border-amber-500/30 text-amber-300'
                            : 'bg-emerald-500/15 border-emerald-500/30 text-emerald-300'
                        }`}
                      >
                        {scan.prediction}
                      </span>
                    </td>
                    <td className="py-3.5 pr-4 font-mono font-bold text-slate-200">
                      {scan.risk_score}/100
                    </td>
                    <td className="py-3.5 text-xs text-slate-400 whitespace-nowrap">
                      {new Date(scan.created_at).toLocaleString()}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
