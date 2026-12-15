import React, { useEffect, useState } from 'react';
import {
  Activity,
  AlertOctagon,
  Flag,
  RefreshCw,
  Search,
  Shield,
  Trash2,
  UserCheck,
  Users,
} from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { adminAPI, getApiErrorMessage } from '../services/api';
import { useAuth } from '../context/AuthContext';
import { useToast } from '../context/ToastContext';
import { SkeletonCard, SkeletonTable } from '../components/Skeleton';

const REPORT_STATUSES = ['Pending', 'Under Review', 'Verified Scam', 'Rejected'];

export default function AdminDashboardPage() {
  const { user: currentAdmin } = useAuth();
  const toast = useToast();

  const [tab, setTab] = useState('overview');
  const [overview, setOverview] = useState(null);
  const [users, setUsers] = useState([]);
  const [reports, setReports] = useState([]);
  const [userSearch, setUserSearch] = useState('');
  const [reportFilter, setReportFilter] = useState('All');
  const [loading, setLoading] = useState(true);
  const [noteDrafts, setNoteDrafts] = useState({});

  const loadAll = async () => {
    setLoading(true);
    try {
      const [ovRes, usrRes, repRes] = await Promise.all([
        adminAPI.getOverview(),
        adminAPI.listUsers(userSearch),
        adminAPI.listReports(reportFilter),
      ]);
      setOverview(ovRes.data);
      setUsers(usrRes.data.users || []);
      setReports(repRes.data.reports || []);
    } catch (err) {
      toast.error(getApiErrorMessage(err, 'Failed to load admin telemetry.'));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAll();
  }, [reportFilter]);

  const handleUserSearch = async (e) => {
    e.preventDefault();
    try {
      const { data } = await adminAPI.listUsers(userSearch);
      setUsers(data.users || []);
    } catch (err) {
      toast.error(getApiErrorMessage(err));
    }
  };

  const handleUpdateRole = async (userId, newRole) => {
    try {
      await adminAPI.updateUserRole(userId, newRole);
      toast.success(`User role updated to ${newRole}.`);
      loadAll();
    } catch (err) {
      toast.error(getApiErrorMessage(err));
    }
  };

  const handleDeleteUser = async (userId, email) => {
    if (!window.confirm(`Delete user account ${email}?`)) return;
    try {
      await adminAPI.deleteUser(userId);
      toast.success('User account deleted.');
      loadAll();
    } catch (err) {
      toast.error(getApiErrorMessage(err));
    }
  };

  const handleUpdateReport = async (reportId, status) => {
    try {
      await adminAPI.updateReport(reportId, {
        status,
        admin_notes: noteDrafts[reportId] ?? undefined,
      });
      toast.success(`Report marked as "${status}".`);
      loadAll();
    } catch (err) {
      toast.error(getApiErrorMessage(err));
    }
  };

  const handleDeleteReport = async (reportId) => {
    if (!window.confirm('Delete this scam report permanently?')) return;
    try {
      await adminAPI.deleteReport(reportId);
      toast.success('Scam report deleted.');
      loadAll();
    } catch (err) {
      toast.error(getApiErrorMessage(err));
    }
  };

  if (loading && !overview) {
    return (
      <div className="space-y-6">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
          <SkeletonCard />
          <SkeletonCard />
          <SkeletonCard />
          <SkeletonCard />
        </div>
        <SkeletonTable rows={6} />
      </div>
    );
  }

  const stats = overview?.stats || {};

  return (
    <div className="space-y-6">
      {/* Header & Tabs */}
      <div className="glass-card p-6 flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div>
          <p className="text-xs font-semibold uppercase tracking-widest text-cyan-400 flex items-center gap-1.5">
            <Shield className="w-3.5 h-3.5" /> Role-Based Admin Console
          </p>
          <h2 className="text-2xl font-bold text-white mt-1">Platform Administration</h2>
          <p className="text-sm text-slate-400">
            Monitor platform-wide threat detection, review reported scams, and manage user accounts.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          {[
            { id: 'overview', label: 'Analytics & Activity' },
            { id: 'reports', label: `Reported Scams (${stats.total_reported_scams ?? 0})` },
            { id: 'users', label: `Users (${stats.total_users ?? 0})` },
          ].map((t) => (
            <button
              key={t.id}
              type="button"
              onClick={() => setTab(t.id)}
              className={`px-4 py-2 rounded-xl text-xs font-semibold transition-all ${
                tab === t.id
                  ? 'bg-gradient-to-r from-blue-600 to-cyan-500 text-white shadow-glow-blue'
                  : 'bg-slate-800/80 text-slate-300 hover:bg-slate-700/80'
              }`}
            >
              {t.label}
            </button>
          ))}
          <button
            type="button"
            onClick={loadAll}
            className="btn-secondary p-2"
            title="Refresh admin data"
          >
            <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
          </button>
        </div>
      </div>

      {/* Platform KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
        {[
          { label: 'Registered Users', val: stats.total_users ?? 0, icon: Users, color: 'text-blue-400 border-blue-500/30 bg-blue-500/10' },
          { label: 'Total Scans Performed', val: stats.total_scans ?? 0, icon: Activity, color: 'text-cyan-400 border-cyan-500/30 bg-cyan-500/10' },
          { label: 'Total Scams Detected', val: stats.total_scams_detected ?? 0, icon: AlertOctagon, color: 'text-rose-400 border-rose-500/30 bg-rose-500/10' },
          { label: 'Reported Scams', val: stats.total_reported_scams ?? 0, sub: `${stats.pending_reports ?? 0} pending review`, icon: Flag, color: 'text-amber-400 border-amber-500/30 bg-amber-500/10' },
        ].map((c, idx) => {
          const Icon = c.icon;
          return (
            <div key={idx} className="glass-card p-5">
              <div className="flex items-center justify-between mb-3">
                <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">
                  {c.label}
                </span>
                <div className={`w-10 h-10 rounded-xl border flex items-center justify-center ${c.color}`}>
                  <Icon className="w-5 h-5" />
                </div>
              </div>
              <p className="text-3xl font-extrabold font-mono text-white">{c.val}</p>
              {c.sub && <p className="text-xs text-amber-300 mt-1">{c.sub}</p>}
            </div>
          );
        })}
      </div>

      {/* TAB 1: Overview & Activity */}
      {tab === 'overview' && (
        <div className="space-y-6">
          <div className="glass-card p-6">
            <h3 className="text-base font-bold text-white mb-1">Platform-Wide Scam Category Analytics</h3>
            <p className="text-xs text-slate-400 mb-4">
              Distribution of threat categories detected across all users
            </p>
            {(overview?.category_analytics || []).length > 0 ? (
              <div className="h-72">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart
                    data={overview.category_analytics}
                    margin={{ top: 10, right: 20, left: -10, bottom: 25 }}
                  >
                    <CartesianGrid strokeDasharray="3 3" stroke="#1E293B" />
                    <XAxis
                      dataKey="category"
                      stroke="#94A3B8"
                      fontSize={11}
                      angle={-15}
                      textAnchor="end"
                    />
                    <YAxis allowDecimals={false} stroke="#64748B" fontSize={11} />
                    <Tooltip
                      contentStyle={{
                        backgroundColor: '#0F172A',
                        border: '1px solid #334155',
                        borderRadius: '12px',
                        color: '#F1F5F9',
                      }}
                    />
                    <Bar dataKey="count" name="Detections" fill="#3B82F6" radius={[6, 6, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            ) : (
              <p className="text-sm text-slate-500 py-10 text-center">
                No scam category telemetry recorded yet.
              </p>
            )}
          </div>

          <div className="glass-card p-6">
            <h3 className="text-base font-bold text-white mb-4">Recent Platform User Activities</h3>
            <div className="overflow-x-auto">
              <table className="w-full text-left border-collapse text-sm">
                <thead>
                  <tr className="border-b border-slate-800 text-[11px] uppercase tracking-wider text-slate-400">
                    <th className="py-3 pr-4">User</th>
                    <th className="py-3 pr-4">Type</th>
                    <th className="py-3 pr-4">Preview</th>
                    <th className="py-3 pr-4">Result</th>
                    <th className="py-3 pr-4">Risk</th>
                    <th className="py-3">Timestamp</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60">
                  {(overview?.recent_activities || []).map((act) => (
                    <tr key={act.id} className="hover:bg-slate-800/30">
                      <td className="py-3 pr-4">
                        <p className="font-semibold text-white text-xs">{act.user_name}</p>
                        <p className="text-[11px] text-slate-500">{act.user_email}</p>
                      </td>
                      <td className="py-3 pr-4 uppercase text-xs font-mono text-slate-300">
                        {act.scan_type}
                      </td>
                      <td className="py-3 pr-4 max-w-xs truncate text-xs text-slate-300">
                        {act.preview}
                      </td>
                      <td className="py-3 pr-4">
                        <span
                          className={`px-2 py-0.5 rounded-md text-xs font-bold border ${
                            act.risk_level === 'High'
                              ? 'bg-rose-500/15 border-rose-500/30 text-rose-300'
                              : act.risk_level === 'Medium'
                              ? 'bg-amber-500/15 border-amber-500/30 text-amber-300'
                              : 'bg-emerald-500/15 border-emerald-500/30 text-emerald-300'
                          }`}
                        >
                          {act.prediction}
                        </span>
                      </td>
                      <td className="py-3 pr-4 font-mono text-xs text-slate-200">{act.risk_score}/100</td>
                      <td className="py-3 text-xs text-slate-500 whitespace-nowrap">
                        {new Date(act.created_at).toLocaleString()}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {/* TAB 2: Reported Scams Moderation */}
      {tab === 'reports' && (
        <div className="glass-card p-6 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <h3 className="text-base font-bold text-white">Reported Scam Moderation Queue</h3>
            <select
              value={reportFilter}
              onChange={(e) => setReportFilter(e.target.value)}
              className="cyber-input w-48 py-2 text-xs"
            >
              <option value="All">All Statuses</option>
              {REPORT_STATUSES.map((s) => (
                <option key={s} value={s}>
                  {s}
                </option>
              ))}
            </select>
          </div>

          {reports.length === 0 ? (
            <p className="text-sm text-slate-500 py-10 text-center">No scam reports found.</p>
          ) : (
            <div className="space-y-4">
              {reports.map((rep) => (
                <div
                  key={rep.id}
                  className="p-5 rounded-xl bg-slate-900/70 border border-slate-800 space-y-3"
                >
                  <div className="flex flex-wrap items-start justify-between gap-3">
                    <div>
                      <span className="px-2.5 py-1 rounded-lg bg-rose-500/15 border border-rose-500/30 text-rose-300 text-xs font-bold">
                        {rep.scam_type}
                      </span>
                      <p className="text-xs text-slate-400 mt-1.5">
                        Reported by <strong className="text-slate-200">{rep.reporter_name}</strong> ({rep.reporter_email}) •{' '}
                        {new Date(rep.created_at).toLocaleString()}
                      </p>
                    </div>
                    <button
                      type="button"
                      onClick={() => handleDeleteReport(rep.id)}
                      className="btn-danger py-1.5 px-3 text-xs"
                    >
                      <Trash2 className="w-3.5 h-3.5" /> Delete
                    </button>
                  </div>

                  <div className="p-3 rounded-lg bg-slate-950/70 border border-slate-800 text-xs text-slate-200 font-mono whitespace-pre-wrap">
                    {rep.message}
                  </div>
                  {rep.suspicious_url && (
                    <p className="text-xs font-mono text-amber-300 break-all">
                      URL: {rep.suspicious_url}
                    </p>
                  )}
                  <p className="text-xs text-slate-400">
                    <strong>Description:</strong> {rep.description}
                  </p>

                  <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-2.5 pt-2 border-t border-slate-800/80">
                    <input
                      type="text"
                      value={noteDrafts[rep.id] ?? rep.admin_notes ?? ''}
                      onChange={(e) =>
                        setNoteDrafts((d) => ({ ...d, [rep.id]: e.target.value }))
                      }
                      placeholder="Optional admin review notes..."
                      className="cyber-input py-2 text-xs flex-1"
                    />
                    <div className="flex flex-wrap gap-1.5">
                      {REPORT_STATUSES.map((st) => (
                        <button
                          key={st}
                          type="button"
                          onClick={() => handleUpdateReport(rep.id, st)}
                          className={`px-3 py-1.5 rounded-lg text-xs font-semibold border transition-all ${
                            rep.status === st
                              ? 'bg-cyan-500/20 border-cyan-400 text-cyan-200'
                              : 'bg-slate-800 border-slate-700 text-slate-400 hover:text-white'
                          }`}
                        >
                          {st}
                        </button>
                      ))}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* TAB 3: User Management */}
      {tab === 'users' && (
        <div className="glass-card p-6 space-y-4">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <h3 className="text-base font-bold text-white">Registered User Management</h3>
            <form onSubmit={handleUserSearch} className="flex gap-2">
              <div className="relative">
                <Search className="w-4 h-4 text-slate-500 absolute left-3 top-1/2 -translate-y-1/2" />
                <input
                  type="text"
                  value={userSearch}
                  onChange={(e) => setUserSearch(e.target.value)}
                  placeholder="Search name or email..."
                  className="cyber-input pl-9 py-2 text-xs w-56"
                />
              </div>
              <button type="submit" className="btn-secondary py-2 px-3 text-xs">
                Search
              </button>
            </form>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse text-sm">
              <thead>
                <tr className="border-b border-slate-800 text-[11px] uppercase tracking-wider text-slate-400">
                  <th className="py-3 pr-4">User</th>
                  <th className="py-3 pr-4">Role</th>
                  <th className="py-3 pr-4">Scans</th>
                  <th className="py-3 pr-4">Reports</th>
                  <th className="py-3 pr-4">Joined</th>
                  <th className="py-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60">
                {users.map((u) => {
                  const isSelf = u.id === currentAdmin?.id;
                  return (
                    <tr key={u.id} className="hover:bg-slate-800/30">
                      <td className="py-3.5 pr-4">
                        <p className="font-semibold text-white">{u.full_name}</p>
                        <p className="text-xs text-slate-400">{u.email}</p>
                      </td>
                      <td className="py-3.5 pr-4">
                        <span
                          className={`px-2.5 py-0.5 rounded-md text-xs font-bold uppercase ${
                            u.role === 'admin'
                              ? 'bg-cyan-500/20 text-cyan-300 border border-cyan-500/30'
                              : 'bg-slate-800 text-slate-300'
                          }`}
                        >
                          {u.role}
                        </span>
                      </td>
                      <td className="py-3.5 pr-4 font-mono text-slate-200">{u.scan_count}</td>
                      <td className="py-3.5 pr-4 font-mono text-slate-200">{u.report_count}</td>
                      <td className="py-3.5 pr-4 text-xs text-slate-400">
                        {new Date(u.created_at).toLocaleDateString()}
                      </td>
                      <td className="py-3.5 text-right whitespace-nowrap">
                        {isSelf ? (
                          <span className="text-xs text-slate-500 italic">Current Admin</span>
                        ) : (
                          <div className="inline-flex items-center gap-2">
                            <button
                              type="button"
                              onClick={() =>
                                handleUpdateRole(u.id, u.role === 'admin' ? 'user' : 'admin')
                              }
                              className="btn-secondary py-1.5 px-2.5 text-xs"
                              title="Toggle Admin Role"
                            >
                              <UserCheck className="w-3.5 h-3.5 text-cyan-400" />
                              {u.role === 'admin' ? 'Demote' : 'Make Admin'}
                            </button>
                            <button
                              type="button"
                              onClick={() => handleDeleteUser(u.id, u.email)}
                              className="p-1.5 rounded-lg bg-rose-500/10 hover:bg-rose-500/20 border border-rose-500/30 text-rose-300"
                              title="Delete user"
                            >
                              <Trash2 className="w-4 h-4" />
                            </button>
                          </div>
                        )}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
