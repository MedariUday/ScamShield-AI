import React from 'react';

export function SkeletonCard() {
  return (
    <div className="glass-card p-6 animate-pulse">
      <div className="flex items-center justify-between mb-4">
        <div className="h-3.5 w-24 bg-slate-800 rounded" />
        <div className="h-9 w-9 bg-slate-800 rounded-xl" />
      </div>
      <div className="h-8 w-20 bg-slate-800 rounded mb-2" />
      <div className="h-3 w-32 bg-slate-800/70 rounded" />
    </div>
  );
}

export function SkeletonChart({ height = 'h-72' }) {
  return (
    <div className={`glass-card p-6 animate-pulse ${height} flex flex-col justify-between`}>
      <div className="space-y-2">
        <div className="h-4 w-44 bg-slate-800 rounded" />
        <div className="h-3 w-64 bg-slate-800/60 rounded" />
      </div>
      <div className="flex items-end gap-3 h-40 pt-4">
        {[45, 72, 35, 88, 60, 52, 78, 40].map((h, i) => (
          <div
            key={i}
            className="flex-1 bg-slate-800/80 rounded-t-lg"
            style={{ height: `${h}%` }}
          />
        ))}
      </div>
    </div>
  );
}

export function SkeletonTable({ rows = 5 }) {
  return (
    <div className="glass-card p-6 animate-pulse space-y-4">
      <div className="h-5 w-48 bg-slate-800 rounded" />
      <div className="space-y-3">
        {Array.from({ length: rows }).map((_, i) => (
          <div key={i} className="h-12 w-full bg-slate-800/60 rounded-xl" />
        ))}
      </div>
    </div>
  );
}
