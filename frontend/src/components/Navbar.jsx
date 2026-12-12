import React from 'react';
import { Layers, Sparkles, RefreshCw, Network, Cpu } from 'lucide-react';

export default function Navbar({ 
  onReset, 
  onLoadSample, 
  isAnalyzing 
}) {
  return (
    <header className="sticky top-0 z-50 backdrop-blur-md bg-white/95 border-b border-slate-200 px-6 py-3.5 shadow-2xs font-sans">
      <div className="max-w-7xl mx-auto flex items-center justify-between">
        {/* Brand Logo & Title */}
        <div className="flex items-center space-x-3.5">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-blue-600 via-indigo-600 to-orange-500 flex items-center justify-center shadow-md text-white font-bold shrink-0">
            <Network className="w-5 h-5" />
          </div>
          <div>
            <div className="flex items-center space-x-2">
              <h1 className="text-base font-black text-slate-900 tracking-tight font-display">
                Attention-Aligned Multimodal Fusion
              </h1>
              <span className="px-2 py-0.5 text-[10px] font-bold bg-blue-100 text-blue-800 border border-blue-200 rounded-full font-sans">
                Edge Intelligence Edition
              </span>
            </div>
            <p className="text-xs text-slate-500 font-medium font-sans">
              Edge Intelligence &bull; Integrating Text, Image, Sensor & Tabular Signals
            </p>
          </div>
        </div>

        {/* Center Architecture Badge */}
        <div className="hidden md:flex items-center space-x-2 px-3.5 py-1.5 rounded-full bg-blue-50 border border-blue-200 text-blue-800 text-xs font-semibold shadow-2xs">
          <Sparkles className="w-3.5 h-3.5 text-orange-500" />
          <span>Multimodal Signal Alignment & Decision Engine</span>
        </div>

        {/* Global Control Badges & Actions */}
        <div className="flex items-center space-x-2.5">
          <div className="hidden lg:flex items-center space-x-1.5 px-2.5 py-1 rounded-lg bg-emerald-50 border border-emerald-200 text-emerald-800 text-[11px] font-mono font-bold" title="OpenRouter AI Engine Active">
            <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
            <span>API Engine: Active</span>
          </div>

          <button
            onClick={onLoadSample}
            disabled={isAnalyzing}
            className="hidden sm:flex items-center space-x-1.5 px-3 py-1.5 bg-gradient-to-r from-blue-600 to-blue-700 hover:from-blue-700 hover:to-blue-800 text-white rounded-lg text-xs font-bold transition-all shadow-xs active:scale-95 disabled:opacity-50"
            title="Load sample multimodal signal datasets"
          >
            <Sparkles className="w-3.5 h-3.5 text-orange-300" />
            <span>Load Demo Bundle</span>
          </button>

          <button
            onClick={onReset}
            disabled={isAnalyzing}
            className="p-1.5 text-slate-500 hover:text-slate-800 hover:bg-slate-100 border border-slate-200 rounded-lg transition-colors disabled:opacity-50"
            title="Clear all uploaded files"
          >
            <RefreshCw className="w-4 h-4" />
          </button>
        </div>
      </div>
    </header>
  );
}
