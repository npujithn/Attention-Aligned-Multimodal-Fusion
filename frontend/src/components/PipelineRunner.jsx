import React from 'react';
import { CheckCircle, Circle, Loader2, Sparkles } from 'lucide-react';
import { PIPELINE_STAGES } from '../utils/multimodalAnalyzer';

export default function PipelineRunner({ currentStage, isAnalyzing }) {
  if (!isAnalyzing && currentStage === 0) return null;

  return (
    <div className="bg-white border-2 border-slate-200 rounded-2xl p-5 shadow-sm transition-all">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center space-x-2">
          <div className="p-1.5 rounded-lg bg-blue-50 text-blue-600 border border-blue-200">
            {isAnalyzing ? (
              <Loader2 className="w-4 h-4 animate-spin text-blue-600" />
            ) : (
              <Sparkles className="w-4 h-4 text-orange-500" />
            )}
          </div>
          <div>
            <h3 className="text-sm font-extrabold text-slate-900 flex items-center gap-2">
              <span>Pipeline Execution Monitor</span>
              <span className="text-[11px] font-mono font-bold px-2 py-0.5 rounded bg-slate-100 text-blue-700 border border-slate-200">
                Stage {Math.min(currentStage, 7)} of 7
              </span>
            </h3>
            <p className="text-xs text-slate-500">
              {isAnalyzing 
                ? 'Ingesting features, aligning temporal/spatial indices, and computing cross-modal attention affinities...'
                : 'Pipeline completed successfully. Multimodal insights ready.'
              }
            </p>
          </div>
        </div>

        <div className="text-right">
          <span className="text-xs font-mono font-extrabold text-orange-600">
            {Math.round((currentStage / 7) * 100)}% Completed
          </span>
        </div>
      </div>

      {/* Stepper Progress Bar (Blue to Orange Gradient) */}
      <div className="w-full bg-slate-100 h-2 rounded-full overflow-hidden mb-5">
        <div 
          className="bg-gradient-to-r from-blue-600 via-blue-500 to-orange-500 h-full transition-all duration-500 ease-out rounded-full"
          style={{ width: `${(currentStage / 7) * 100}%` }}
        />
      </div>

      {/* Stage Grid */}
      <div className="grid grid-cols-1 md:grid-cols-4 lg:grid-cols-7 gap-2">
        {PIPELINE_STAGES.map((stage) => {
          const isDone = currentStage > stage.id;
          const isCurrent = currentStage === stage.id && isAnalyzing;

          return (
            <div
              key={stage.id}
              className={`p-2.5 rounded-xl border transition-all ${
                isCurrent
                  ? 'bg-blue-50 border-blue-400 shadow-2xs'
                  : isDone
                  ? 'bg-orange-50/60 border-orange-200'
                  : 'bg-slate-50 border-slate-200 opacity-60'
              }`}
            >
              <div className="flex items-center space-x-1.5 mb-1">
                {isDone ? (
                  <CheckCircle className="w-3.5 h-3.5 text-orange-600 flex-shrink-0" />
                ) : isCurrent ? (
                  <Loader2 className="w-3.5 h-3.5 text-blue-600 animate-spin flex-shrink-0" />
                ) : (
                  <Circle className="w-3.5 h-3.5 text-slate-400 flex-shrink-0" />
                )}
                <span className={`text-xs font-bold truncate ${
                  isCurrent ? 'text-blue-800' : isDone ? 'text-orange-800' : 'text-slate-500'
                }`}>
                  {stage.name}
                </span>
              </div>
              <p className="text-[10px] text-slate-500 line-clamp-2 leading-snug">
                {stage.desc}
              </p>
            </div>
          );
        })}
      </div>
    </div>
  );
}
