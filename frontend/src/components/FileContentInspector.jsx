import React, { useState } from 'react';
import { Table, FileText, Activity, Image as ImageIcon, BarChart3, ChevronRight, Eye, Layers, Search, Sparkles } from 'lucide-react';

export default function FileContentInspector({ manifest }) {
  if (!manifest || !Array.isArray(manifest) || manifest.length === 0) return null;

  const [activeFileIndex, setActiveFileIndex] = useState(0);
  const [searchTerm, setSearchTerm] = useState('');
  const activeFile = manifest[activeFileIndex] || manifest[0];

  const getModalityIcon = (mod) => {
    switch (mod) {
      case 'sensor':
        return <Activity className="w-4 h-4 text-blue-600" />;
      case 'tabular':
        return <Table className="w-4 h-4 text-orange-600" />;
      case 'pdf':
        return <FileText className="w-4 h-4 text-orange-600" />;
      case 'text':
        return <FileText className="w-4 h-4 text-blue-600" />;
      case 'image':
        return <ImageIcon className="w-4 h-4 text-orange-600" />;
      case 'tableau':
        return <BarChart3 className="w-4 h-4 text-blue-600" />;
      default:
        return <Layers className="w-4 h-4 text-slate-600" />;
    }
  };

  const sampleRows = Array.isArray(activeFile.sampleRows) ? activeFile.sampleRows : [];
  const columns = Array.isArray(activeFile.columns) && activeFile.columns.length > 0
    ? activeFile.columns
    : (sampleRows.length > 0 ? Object.keys(sampleRows[0]) : []);

  const filteredRows = sampleRows.filter(r => {
    if (!searchTerm.trim()) return true;
    return Object.values(r).some(val => 
      String(val).toLowerCase().includes(searchTerm.toLowerCase())
    );
  });

  const stats = activeFile.summaryStats || {};

  return (
    <div className="bg-white border-2 border-slate-200 rounded-2xl p-6 shadow-sm space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-4 border-b border-slate-200">
        <div>
          <h3 className="text-base font-extrabold text-slate-900 flex items-center gap-2">
            <Eye className="w-4 h-4 text-blue-600" />
            <span>Uploaded Data Stream & Field Schema Inspector</span>
            <span className="text-[10px] px-2 py-0.5 rounded bg-blue-50 text-blue-700 border border-blue-200 font-bold">
              Tabular & Document Matrix
            </span>
          </h3>
          <p className="text-xs text-slate-500 mt-0.5">
            Examine raw records, extracted parameters, and schema headers across uploaded files.
          </p>
        </div>

        <span className="text-xs font-mono font-bold px-2.5 py-1 rounded bg-slate-100 text-slate-700 border border-slate-200 self-start sm:self-auto">
          {manifest.length} {manifest.length === 1 ? 'File Ingested' : 'Files Ingested'}
        </span>
      </div>

      {/* File Selector Tabs (PowerBI Style) */}
      <div className="flex flex-wrap gap-2">
        {manifest.map((f, idx) => {
          const isActive = idx === activeFileIndex;
          const isOrange = f.modality === 'tabular' || f.modality === 'image' || f.modality === 'pdf';
          return (
            <button
              key={f.name || idx}
              onClick={() => {
                setActiveFileIndex(idx);
                setSearchTerm('');
              }}
              className={`flex items-center space-x-2 px-3.5 py-2 rounded-xl text-xs font-bold transition-all border ${
                isActive
                  ? isOrange
                    ? 'bg-orange-600 text-white border-orange-600 shadow-xs'
                    : 'bg-blue-600 text-white border-blue-600 shadow-xs'
                  : 'bg-slate-50 text-slate-700 border-slate-200 hover:border-slate-300 hover:bg-slate-100'
              }`}
            >
              {getModalityIcon(f.modality)}
              <span className="truncate max-w-[160px]">{f.name}</span>
              <span className={`text-[10px] px-1.5 py-0.2 rounded-full font-mono ${isActive ? 'bg-white/25 text-white' : 'bg-slate-200 text-slate-700'}`}>
                {f.label?.split(' ')[0] || f.modality}
              </span>
            </button>
          );
        })}
      </div>

      {/* Active File Summary Stats Cards */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
        <div className="bg-slate-50 border border-slate-200 rounded-xl p-3">
          <span className="text-[10px] text-slate-500 font-bold uppercase block">Total Rows / Lines</span>
          <span className="text-base font-black text-slate-900 font-mono">
            {(activeFile.rows || sampleRows.length).toLocaleString()}
          </span>
        </div>

        <div className="bg-slate-50 border border-slate-200 rounded-xl p-3">
          <span className="text-[10px] text-slate-500 font-bold uppercase block">Attributes / Fields</span>
          <span className="text-base font-black text-blue-600 font-mono">
            {columns.length} Columns
          </span>
        </div>

        <div className="bg-slate-50 border border-slate-200 rounded-xl p-3">
          <span className="text-[10px] text-slate-500 font-bold uppercase block">Ingestion Pipeline</span>
          <span className="text-xs font-bold text-orange-600 truncate block mt-1" title={activeFile.pipeline}>
            {activeFile.pipeline || 'Auto Ingestion'}
          </span>
        </div>

        <div className="bg-slate-50 border border-slate-200 rounded-xl p-3">
          <span className="text-[10px] text-slate-500 font-bold uppercase block">Data Quality Rating</span>
          <span className="text-base font-black text-blue-600 font-mono">
            {activeFile.quality || 99}% Clean
          </span>
        </div>
      </div>

      {/* Additional Stats Context if available */}
      {stats.numeric_metrics && Object.keys(stats.numeric_metrics).length > 0 && (
        <div className="bg-slate-50 border border-slate-200 rounded-xl p-3.5 space-y-2">
          <span className="text-[11px] font-bold text-slate-700 uppercase tracking-wider block">
            Extracted Numeric Metric Ranges
          </span>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-2">
            {Object.entries(stats.numeric_metrics).slice(0, 6).map(([col, m]) => (
              <div key={col} className="bg-white border border-slate-200 rounded-lg p-2 text-xs">
                <span className="text-slate-800 font-bold truncate block">{col}</span>
                <div className="flex items-center justify-between text-[11px] font-mono mt-1">
                  <span className="text-slate-500">Min: <strong className="text-slate-700">{m.min}</strong></span>
                  <span className="text-orange-600 font-bold">Avg: {m.avg}</span>
                  <span className="text-slate-500">Max: <strong className="text-slate-700">{m.max}</strong></span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Row-by-Row Table Explorer */}
      <div className="space-y-2">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 text-xs text-slate-600 px-1">
          <div className="flex items-center space-x-2">
            <span className="font-medium">
              Displaying records from <code className="text-blue-700 font-mono font-bold">{activeFile.name}</code>:
            </span>
            <span className="text-slate-500 font-mono text-[11px]">
              ({sampleRows.length} rows loaded)
            </span>
          </div>

          <div className="relative w-full sm:w-60">
            <Search className="w-3.5 h-3.5 text-slate-400 absolute left-2.5 top-2.5 pointer-events-none" />
            <input
              type="text"
              placeholder="Search records..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="w-full bg-slate-50 border border-slate-200 rounded-lg pl-8 pr-3 py-1.5 text-xs text-slate-900 placeholder-slate-400 focus:outline-none focus:border-blue-500 transition-colors"
            />
          </div>
        </div>

        <div className="bg-white border border-slate-200 rounded-xl overflow-hidden shadow-2xs">
          <div className="overflow-x-auto max-h-72">
            <table className="w-full text-left border-collapse text-xs">
              <thead>
                <tr className="bg-slate-100 border-b border-slate-200 sticky top-0 z-10 text-slate-700">
                  <th className="py-2.5 px-3 font-mono text-[11px] text-slate-500 w-12 text-center font-bold">#</th>
                  {columns.map((col, i) => (
                    <th key={i} className="py-2.5 px-3 font-bold text-slate-700 font-mono text-[11px] whitespace-nowrap">
                      {col}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 text-slate-700">
                {filteredRows.length > 0 ? (
                  filteredRows.map((row, rIdx) => (
                    <tr key={rIdx} className="hover:bg-slate-50 transition-colors font-mono text-[11px]">
                      <td className="py-2 px-3 text-slate-400 text-center font-mono">{rIdx + 1}</td>
                      {columns.map((col, cIdx) => (
                        <td key={cIdx} className="py-2 px-3 text-slate-800 whitespace-nowrap max-w-[240px] truncate">
                          {row[col] !== undefined && row[col] !== null ? String(row[col]) : '-'}
                        </td>
                      ))}
                    </tr>
                  ))
                ) : (
                  <tr>
                    <td colSpan={columns.length + 1} className="py-6 text-center text-slate-500">
                      {searchTerm ? 'No matching records found for search.' : 'No preview records available.'}
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
}
