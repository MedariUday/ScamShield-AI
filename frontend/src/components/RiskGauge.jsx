import React from 'react';

const RISK_STYLES = {
  Low: {
    stroke: '#10B981',
    glow: 'drop-shadow(0 0 10px rgba(16, 185, 129, 0.45))',
    text: 'text-emerald-400',
    badge: 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30',
  },
  Medium: {
    stroke: '#F59E0B',
    glow: 'drop-shadow(0 0 10px rgba(245, 158, 11, 0.45))',
    text: 'text-amber-400',
    badge: 'bg-amber-500/15 text-amber-300 border-amber-500/30',
  },
  High: {
    stroke: '#F43F5E',
    glow: 'drop-shadow(0 0 12px rgba(244, 63, 94, 0.5))',
    text: 'text-rose-400',
    badge: 'bg-rose-500/15 text-rose-300 border-rose-500/30',
  },
};

export default function RiskGauge({ score = 0, level = 'Low', size = 148 }) {
  const safeScore = Math.max(0, Math.min(100, Number(score) || 0));
  const style = RISK_STYLES[level] || RISK_STYLES.Low;
  const strokeWidth = 11;
  const radius = (size - strokeWidth) / 2;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (safeScore / 100) * circumference;

  return (
    <div className="flex flex-col items-center">
      <div className="relative" style={{ width: size, height: size }}>
        <svg width={size} height={size} className="-rotate-90">
          <circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            fill="transparent"
            stroke="#1E293B"
            strokeWidth={strokeWidth}
          />
          <circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            fill="transparent"
            stroke={style.stroke}
            strokeWidth={strokeWidth}
            strokeDasharray={circumference}
            strokeDashoffset={offset}
            strokeLinecap="round"
            style={{
              filter: style.glow,
              transition: 'stroke-dashoffset 0.7s cubic-bezier(0.22, 1, 0.36, 1)',
            }}
          />
        </svg>
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <span className={`text-4xl font-extrabold font-mono tracking-tight ${style.text}`}>
            {safeScore}
          </span>
          <span className="text-[11px] uppercase tracking-wider text-slate-400 font-semibold">
            Risk Score
          </span>
        </div>
      </div>
      <span
        className={`mt-3 px-3 py-1 rounded-full text-xs font-semibold border ${style.badge}`}
      >
        {level} Risk
      </span>
    </div>
  );
}
