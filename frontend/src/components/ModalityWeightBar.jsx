import React from 'react';
import { PieChart, Sliders, Info } from 'lucide-react';

export default function ModalityWeightBar({ contributions }) {
  if (!contributions || !Array.isArray(contributions) || contributions.length === 0) {
    return null;
  }

  return (
    <div className="bg-white border-2 border-slate-300 rounded-2xl p-6 shadow-xs font-sans">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h3 className="text-sm font-bold text-slate-900 flex items-center gap-2">
            <Sliders className="w-4 h-4 text-purple-600" />
            <span>Modality-Aware Gated Contributions</span>
          </h3>
          <p className="text-xs text-slate-500 mt-0.5">
            Dynamic gating weights learned via <code className="text-purple-700 bg-purple-50 px-1 py-0.5 rounded font-mono text-[11px]">\alpha = Softmax(W_g \cdot F)</code>
          </p>
        </div>
        <span className="text-[11px] font-mono px-2.5 py-1 rounded bg-purple-50 text-purple-700 border border-purple-200 font-bold">
          $\sum \alpha_m = 100\%$
        </span>
      </div>

      {/* Segmented Progress Bar */}
      <div className="h-4 w-full rounded-xl overflow-hidden bg-slate-100 flex p-0.5 border border-slate-200 gap-0.5 mb-6">
        {contributions.map((mod, idx) => {
          const pct = Number(mod?.percentage) || 0;
          return (
            <div
              key={idx}
              style={{ width: `${pct}%`, backgroundColor: mod?.color || '#3b82f6' }}
              className="h-full rounded-sm transition-all duration-700 ease-out hover:brightness-110"
              title={`${mod?.name || 'Modality'}: ${pct}%`}
            />
          );
        })}
      </div>

      {/* Contribution Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
        {contributions.map((mod, idx) => {
          const pct = Number(mod?.percentage) || 0;
          const features = Array.isArray(mod?.features) ? mod.features : ['Feature extraction complete'];

          return (
            <div
              key={idx}
              className="bg-slate-50/80 border border-slate-200 rounded-xl p-3.5 hover:border-slate-300 hover:bg-white transition-all shadow-2xs"
            >
              <div className="flex items-center justify-between mb-2">
                <div className="flex items-center space-x-2">
                  <span className="w-2.5 h-2.5 rounded-full" style={{ backgroundColor: mod?.color || '#3b82f6' }} />
                  <span className="text-xs font-bold text-slate-800">{mod?.name || 'Modality'} Modality</span>
                </div>
                <span className="text-sm font-extrabold text-slate-900 font-mono">
                  {pct}%
                </span>
              </div>

              <div className="space-y-1 pt-1 border-t border-slate-200 text-xs">
                {features.map((feat, fIdx) => (
                  <span key={fIdx} className="block text-[11px] text-slate-600 truncate">
                    • {feat}
                  </span>
                ))}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
