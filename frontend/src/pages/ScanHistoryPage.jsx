import React, { useCallback, useEffect, useState } from 'react';
import {
  ArrowUpDown,
  ChevronLeft,
  ChevronRight,
  Eye,
  Filter,
  History,
  Search,
  Trash2,
  X,
} from 'lucide-react';
import { getApiErrorMessage, historyAPI } from '../services/api';
import { useToast } from '../context/ToastContext';
import { SkeletonTable } from '../components/Skeleton';
import ScanResultCard from '../components/ScanResultCard';

export default function ScanHistoryPage() {
  const toast = useToast();
  const [items, setItems] = useState([]);
  const [total, setTotal] = useState(0);
  const [totalPages, setTotalPages] = useState(1);
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState('');
  const [scanType, setScanType] = useState('');
  const [riskLevel, setRiskLevel] = useState('');
  const [sort, setSort] = useState('desc');
  const [loading, setLoading] = useState(true);

  const [selectedScan, setSelectedScan] = useState(null);
  const [detailLoading, setDetailLoading] = useState(false);

  const fetchHistory = useCallback(async () => {
    setLoading(true);
    try {
      const { data } = await historyAPI.list({
        page,
        limit: 10,
        sort,
        ...(search.trim() ? { search: search.trim() } : {}),
        ...(scanType ? { scan_type: scanType } : {}),
        ...(riskLevel ? { risk_level: riskLevel } : {}),
      });
      setItems(data.items || []);
      setTotal(data.total || 0);
      setTotalPages(data.total_pages || 1);
    } catch (err) {
      toast.error(getApiErrorMessage(err, 'Failed to fetch scan history.'));
    } finally {
      setLoading(false);
    }
  }, [page, sort, search, scanType, riskLevel]);

  useEffect(() => {
    const timer = setTimeout(() => {
      fetchHistory();
    }, 200);
    return () => clearTimeout(timer);
  }, [fetchHistory]);

  const handleViewDetails = async (scanId) => {
    setDetailLoading(true);
    try {
      const { data } = await historyAPI.getById(scanId);
      setSelectedScan(data);
    } catch (err) {
      toast.error(getApiErrorMessage(err));
    } finally {
      setDetailLoading(false);
    }
  };

  const handleDelete = async (scanId) => {
    if (!window.confirm('Delete this scan record permanently from history?')) return;
    try {
      await historyAPI.delete(scanId);
      toast.success('Scan record deleted.');
      if (selectedScan?.id === scanId) setSelectedScan(null);
      fetchHistory();
    } catch (err) {
      toast.error(getApiErrorMessage(err));
    }
  };

  return (
    <div className="space-y-6">
      <div className="glass-card p-6 space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <h2 className="text-xl font-bold text-white flex items-center gap-2.5">
              <History className="w-6 h-6 text-cyan-400" />
              Scan History
            </h2>
            <p className="text-sm text-slate-400 mt-1">
              Search, filter, inspect detailed reports, or remove past scans ({total} total records).
            </p>
          </div>
          <button
            type="button"
            onClick={() => {
              setSort((s) => (s === 'desc' ? 'asc' : 'desc'));
              setPage(1);
            }}
            className="btn-secondary text-xs self-start"
          >
            <ArrowUpDown className="w-4 h-4" />
            Date: {sort === 'desc' ? 'Newest First' : 'Oldest First'}
          </button>
        </div>

        {/* Filter Controls */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
          <div className="relative lg:col-span-2">
            <Search className="w-4 h-4 text-slate-500 absolute left-3.5 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              value={search}
              onChange={(e) => {
                setSearch(e.target.value);
                setPage(1);
              }}
              placeholder="Search scanned text, category, or result..."
              className="cyber-input pl-10 py-2.5"
            />
          </div>

          <div className="relative">
            <Filter className="w-4 h-4 text-slate-500 absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none" />
            <select
              value={scanType}
              onChange={(e) => {
                setScanType(e.target.value);
                setPage(1);
              }}
              className="cyber-input pl-10 py-2.5"
            >
              <option value="">All Scan Types</option>
              <option value="message">Message</option>
              <option value="email">Email</option>
              <option value="url">URL</option>
            </select>
          </div>

          <select
            value={riskLevel}
            onChange={(e) => {
              setRiskLevel(e.target.value);
              setPage(1);
            }}
            className="cyber-input py-2.5"
          >
            <option value="">All Risk Levels</option>
            <option value="High">High Risk (61–100)</option>
            <option value="Medium">Medium Risk (31–60)</option>
            <option value="Low">Low Risk (0–30)</option>
          </select>
        </div>
      </div>

      {/* Table */}
      {loading ? (
        <SkeletonTable rows={6} />
      ) : items.length === 0 ? (
        <div className="glass-card p-12 text-center space-y-2">
          <History className="w-10 h-10 text-slate-700 mx-auto" />
          <p className="text-slate-300 font-semibold">No scan records match your filters</p>
          <p className="text-xs text-slate-500">
            Try clearing search filters or run a new message, email, or URL scan.
          </p>
        </div>
      ) : (
        <div className="glass-card overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="border-b border-slate-800 bg-slate-900/50 text-[11px] uppercase tracking-wider text-slate-400">
                  <th className="py-3.5 px-4">Scan ID</th>
                  <th className="py-3.5 px-4">Type</th>
                  <th className="py-3.5 px-4">Scanned Content</th>
                  <th className="py-3.5 px-4">Result</th>
                  <th className="py-3.5 px-4">Risk Score</th>
                  <th className="py-3.5 px-4">Date</th>
                  <th className="py-3.5 px-4 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60 text-sm">
                {items.map((item) => (
                  <tr key={item.id} className="hover:bg-slate-800/30 transition-colors">
                    <td className="py-3.5 px-4 font-mono text-xs text-slate-500">
                      #{item.id.slice(-6)}
                    </td>
                    <td className="py-3.5 px-4">
                      <span className="px-2.5 py-1 rounded-lg bg-slate-800 text-slate-200 text-xs font-semibold uppercase">
                        {item.scan_type}
                      </span>
                    </td>
                    <td className="py-3.5 px-4 max-w-xs">
                      <p className="truncate text-slate-200">{item.scanned_content_preview}</p>
                      <p className="text-[11px] text-slate-500">{item.category}</p>
                    </td>
                    <td className="py-3.5 px-4">
                      <span
                        className={`px-2.5 py-1 rounded-lg text-xs font-bold border ${
                          item.risk_level === 'High'
                            ? 'bg-rose-500/15 border-rose-500/30 text-rose-300'
                            : item.risk_level === 'Medium'
                            ? 'bg-amber-500/15 border-amber-500/30 text-amber-300'
                            : 'bg-emerald-500/15 border-emerald-500/30 text-emerald-300'
                        }`}
                      >
                        {item.prediction}
                      </span>
                    </td>
                    <td className="py-3.5 px-4 font-mono font-bold text-slate-200">
                      {item.risk_score}/100
                    </td>
                    <td className="py-3.5 px-4 text-xs text-slate-400 whitespace-nowrap">
                      {new Date(item.created_at).toLocaleString()}
                    </td>
                    <td className="py-3.5 px-4 text-right whitespace-nowrap">
                      <div className="inline-flex items-center gap-2">
                        <button
                          type="button"
                          onClick={() => handleViewDetails(item.id)}
                          className="p-2 rounded-lg bg-blue-500/10 hover:bg-blue-500/20 border border-blue-500/30 text-blue-300 transition-colors"
                          title="View detailed report"
                        >
                          <Eye className="w-4 h-4" />
                        </button>
                        <button
                          type="button"
                          onClick={() => handleDelete(item.id)}
                          className="p-2 rounded-lg bg-rose-500/10 hover:bg-rose-500/20 border border-rose-500/30 text-rose-300 transition-colors"
                          title="Delete scan"
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* Pagination */}
          <div className="px-4 py-3.5 border-t border-slate-800 flex items-center justify-between text-xs text-slate-400">
            <span>
              Page <strong className="text-white">{page}</strong> of{' '}
              <strong className="text-white">{totalPages}</strong> ({total} scans)
            </span>
            <div className="flex items-center gap-2">
              <button
                type="button"
                disabled={page <= 1}
                onClick={() => setPage((p) => Math.max(1, p - 1))}
                className="btn-secondary py-1.5 px-3 text-xs"
              >
                <ChevronLeft className="w-4 h-4" /> Prev
              </button>
              <button
                type="button"
                disabled={page >= totalPages}
                onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
                className="btn-secondary py-1.5 px-3 text-xs"
              >
                Next <ChevronRight className="w-4 h-4" />
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Detail Modal */}
      {(selectedScan || detailLoading) && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/75 backdrop-blur-sm overflow-y-auto">
          <div className="relative w-full max-w-4xl max-h-[90vh] overflow-y-auto bg-[#070C1B] border border-slate-700 rounded-2xl p-6 space-y-5 shadow-2xl">
            <div className="flex items-center justify-between border-b border-slate-800 pb-4">
              <div>
                <h3 className="text-lg font-bold text-white">Detailed Scan Report</h3>
                {selectedScan && (
                  <p className="text-xs text-slate-400 font-mono">
                    ID: {selectedScan.id} • {new Date(selectedScan.created_at).toLocaleString()}
                  </p>
                )}
              </div>
              <button
                type="button"
                onClick={() => setSelectedScan(null)}
                className="p-2 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            {detailLoading ? (
              <div className="py-12 text-center text-slate-400">Loading full report...</div>
            ) : (
              selectedScan && (
                <>
                  <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800">
                    <p className="text-[11px] uppercase tracking-wider text-slate-400 mb-1.5 font-semibold">
                      Original Scanned Content ({selectedScan.scan_type})
                    </p>
                    <p className="text-sm text-slate-200 whitespace-pre-wrap break-words font-mono">
                      {selectedScan.scanned_content}
                    </p>
                  </div>
                  <ScanResultCard result={selectedScan} showFeedback={false} />
                </>
              )
            )}
          </div>
        </div>
      )}
    </div>
  );
}
