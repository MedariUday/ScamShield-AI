import React from 'react';
import { ShieldCheck } from 'lucide-react';

export default function Logo({ collapsed = false, size = 'md' }) {
  const boxSizes = {
    sm: 'w-8 h-8 rounded-lg',
    md: 'w-10 h-10 rounded-xl',
    lg: 'w-12 h-12 rounded-2xl',
  };
  const iconSizes = {
    sm: 'w-4 h-4',
    md: 'w-5 h-5',
    lg: 'w-7 h-7',
  };

  return (
    <div className="flex items-center gap-3 select-none">
      <div
        className={`${boxSizes[size]} relative flex items-center justify-center bg-gradient-to-br from-blue-600 via-blue-500 to-cyan-400 shadow-lg shadow-blue-600/30 shrink-0`}
      >
        <ShieldCheck className={`${iconSizes[size]} text-white stroke-[2.2]`} />
        <span className="absolute -bottom-0.5 -right-0.5 w-2.5 h-2.5 rounded-full bg-cyan-300 ring-2 ring-[#050814]" />
      </div>
      {!collapsed && (
        <div className="flex flex-col leading-tight">
          <span className="text-lg font-extrabold tracking-tight text-white">
            ScamShield{' '}
            <span className="bg-gradient-to-r from-blue-400 to-cyan-300 bg-clip-text text-transparent">
              AI
            </span>
          </span>
          <span className="text-[10px] font-medium uppercase tracking-[0.18em] text-slate-400">
            Threat Defense
          </span>
        </div>
      )}
    </div>
  );
}
