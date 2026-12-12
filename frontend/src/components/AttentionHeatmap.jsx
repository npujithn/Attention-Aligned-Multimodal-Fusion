import React from 'react';
import { Network, Sparkles, HelpCircle } from 'lucide-react';

export default function AttentionHeatmap({ matrix }) {
  if (!matrix || !Array.isArray(matrix) || matrix.length === 0) return null;

  // Dynamically extract modalities present in the matrix
  const modalities = Array.from(
    new Set(matrix.flatMap(m => [m?.source, m?.target]).filter(Boolean))
  );

  if (modalities.length === 0) return null;

  const getPairScore = (src, tgt) => {
    if (src === tgt) return 1.0;
    const match = matrix.find(
      m => (m?.source === src && m?.target === tgt) || (m?.source === tgt && m?.target === src)
    );
    const score = Number(match?.score);
    return isNaN(score) ? 0.5 : score;
  };

  const getHeatmapColor = (score) => {
    if (score >= 0.8) return 'bg-blue-600 text-white font-bold shadow-2xs';
    if (score >= 0.7) return 'bg-blue-500 text-white font-semibold';
    if (score >= 0.6) return 'bg-blue-100 text-blue-900 font-semibold border border-blue-200';
    return 'bg-slate-100 text-slate-700 border border-slate-200/60';
  };

  return (
    <div className="bg-white border-2 border-slate-300 rounded-2xl p-6 shadow-xs font-sans">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 mb-5">
        <div>
          <h3 className="text-sm font-bold text-slate-900 flex items-center gap-2">
            <Network className="w-4 h-4 text-blue-600" />
            <span>Cross-Modal Attention Affinity Matrix</span>
            <span className="text-[10px] px-2 py-0.5 rounded bg-blue-50 text-blue-700 border border-blue-200 font-semibold">
              Edge Multimodal Alignment ⭐
            </span>
          </h3>
          <p className="text-xs text-slate-500 mt-0.5">
            Learned inter-modality coupling weights from Multi-Head Cross-Attention: <code className="font-mono text-[11px] text-blue-700 bg-blue-50 px-1 py-0.5 rounded">A = Softmax(QK^T / √d_k)</code>
          </p>
        </div>
        <span className="text-xs font-mono px-2.5 py-1 rounded bg-slate-100 text-slate-700 border border-slate-200 font-semibold">
          {modalities.length} {modalities.length === 1 ? 'Modality' : 'Modalities'} Aligned
        </span>
      </div>

      {/* Grid: 2D Affinity Matrix & Pair Ranking */}
      <div className="grid lg:grid-cols-12 gap-6 items-center">
        {/* Dynamic Affinity Matrix Heatmap */}
        <div className="lg:col-span-6 bg-slate-50/80 p-4 rounded-xl border border-slate-200">
          <div className="text-xs font-semibold text-slate-600 mb-3 text-center">
            Pairwise Inter-Modality Attention Heatmap ({modalities.length}x{modalities.length})
          </div>

          <div 
            className="grid gap-1 text-center font-mono text-xs"
            style={{ gridTemplateColumns: `repeat(${modalities.length + 1}, minmax(0, 1fr))` }}
          >
            {/* Header Row */}
            <div className="p-2 text-slate-500 text-[10px] font-semibold">Modality</div>
            {modalities.map((m, idx) => (
              <div key={idx} className="p-2 text-slate-800 font-bold text-[10px] truncate" title={m}>
                {m}
              </div>
            ))}

            {/* Rows */}
            {modalities.map((rowMod, rIdx) => (
              <React.Fragment key={rIdx}>
                <div className="p-2 font-bold text-slate-700 text-left text-[10px] flex items-center truncate" title={rowMod}>
                  {rowMod}
                </div>
                {modalities.map((colMod, cIdx) => {
                  const score = getPairScore(rowMod, colMod);
                  return (
                    <div
                      key={cIdx}
                      className={`p-2 rounded flex items-center justify-center transition-all duration-200 hover:scale-105 ${getHeatmapColor(score)}`}
                      title={`${rowMod} ↔ ${colMod}: ${(Number(score) || 0).toFixed(4)}`}
                    >
                      {(Number(score) || 0).toFixed(2)}
                    </div>
                  );
                })}
              </React.Fragment>
            ))}
          </div>

          <div className="flex items-center justify-between text-[10px] text-slate-500 mt-3 px-1">
            <span>Low Coupling (0.50)</span>
            <div className="w-24 h-2 rounded bg-gradient-to-r from-slate-200 via-blue-300 to-blue-600"></div>
            <span>High Coupling (1.00)</span>
          </div>
        </div>

        {/* Ranked Cross-Modal Synergies */}
        <div className="lg:col-span-6 space-y-2.5">
          <div className="text-xs font-semibold text-slate-600 px-1 mb-1">
            Top Learned Modality Interactions
          </div>

          {matrix.map((item, idx) => {
            const score = Number(item?.score) || 0;
            const source = item?.source || 'Modality A';
            const target = item?.target || 'Modality B';
            const label = item?.label || `Cross-modal interaction between ${source} and ${target}`;

            return (
              <div
                key={idx}
                className="bg-slate-50/80 border border-slate-200 rounded-xl p-3 flex items-center justify-between hover:border-blue-300 hover:bg-white transition-all shadow-2xs"
              >
                <div className="min-w-0 pr-3">
                  <div className="flex items-center space-x-2">
                    <span className="text-xs font-bold text-slate-900">
                      {source} <span className="text-blue-600">↔</span> {target}
                    </span>
                    <span className="text-[10px] px-1.5 py-0.2 rounded bg-slate-200/80 text-slate-600 font-mono">
                      Head Avg
                    </span>
                  </div>
                  <p className="text-[11px] text-slate-500 truncate mt-0.5">
                    {label}
                  </p>
                </div>

                <div className="text-right flex-shrink-0">
                  <span className="text-sm font-bold font-mono text-blue-700">
                    {score.toFixed(4)}
                  </span>
                  <div className="w-16 bg-slate-200 h-1 rounded-full mt-1 overflow-hidden">
                    <div
                      className="bg-blue-600 h-full rounded-full"
                      style={{ width: `${Math.min(100, Math.max(0, score * 100))}%` }}
                    />
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
