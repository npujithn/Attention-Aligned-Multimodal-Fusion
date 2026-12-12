import React, { useState, useRef } from 'react';
import { 
  UploadCloud, File, FileText, Image as ImageIcon, 
  Activity, Table, BarChart3, Trash2, CheckCircle2, 
  AlertCircle, ArrowRight, Sparkles 
} from 'lucide-react';
import { detectModality, formatBytes } from '../utils/modalityDetector';

export default function FileUploader({ files, setFiles, onAnalyze, isAnalyzing, onLoadSample }) {
  const [isDragOver, setIsDragOver] = useState(false);
  const fileInputRef = useRef(null);

  const handleDragOver = (e) => {
    e.preventDefault();
    setIsDragOver(true);
  };

  const handleDragLeave = (e) => {
    e.preventDefault();
    setIsDragOver(false);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragOver(false);
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      processFiles(Array.from(e.dataTransfer.files));
    }
  };

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files.length > 0) {
      processFiles(Array.from(e.target.files));
    }
  };

  const processFiles = (newFiles) => {
    const formatted = newFiles.map((file, idx) => {
      const info = detectModality(file);
      return {
        id: `upload-${Date.now()}-${idx}`,
        name: file.name,
        size: file.size,
        type: file.type || 'application/octet-stream',
        modality: info.modality,
        label: info.label,
        color: info.color,
        pipeline: info.pipeline,
        extractor: info.extractor,
        fileObject: file
      };
    });

    setFiles((prev) => {
      const existingNames = new Set(prev.map(f => f.name));
      const filtered = formatted.filter(f => !existingNames.has(f.name));
      return [...prev, ...filtered];
    });
  };

  const removeFile = (id) => {
    setFiles(prev => prev.filter(f => f.id !== id));
  };

  const getModalityIcon = (modality) => {
    switch (modality) {
      case 'sensor': return <Activity className="w-4 h-4 text-blue-600" />;
      case 'tabular': return <Table className="w-4 h-4 text-orange-600" />;
      case 'pdf': return <FileText className="w-4 h-4 text-orange-600" />;
      case 'text': return <FileText className="w-4 h-4 text-blue-600" />;
      case 'image': return <ImageIcon className="w-4 h-4 text-orange-600" />;
      case 'tableau': return <BarChart3 className="w-4 h-4 text-blue-600" />;
      default: return <File className="w-4 h-4 text-slate-600" />;
    }
  };

  const getModalityBadgeStyle = (color) => {
    if (color === 'orange') return 'bg-orange-50 text-orange-700 border-orange-200';
    return 'bg-blue-50 text-blue-700 border-blue-200';
  };

  return (
    <div className="bg-white border-2 border-slate-200 rounded-2xl p-6 shadow-sm">
      {/* Section Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-5">
        <div>
          <h2 className="text-lg font-black text-slate-900 flex items-center gap-2">
            <span>Multi-Modal Ingestion Portal</span>
            <span className="text-xs px-2.5 py-0.5 rounded-full bg-slate-100 text-slate-700 border border-slate-200 font-mono font-bold">
              {files.length} {files.length === 1 ? 'file' : 'files'}
            </span>
          </h2>
          <p className="text-xs text-slate-500 mt-0.5">
            Ingest heterogeneous files: Sensor CSVs, Clinical Tabular data, PDF Reports, Geospatial Tiles, and Tableau workbooks.
          </p>
        </div>

        <div className="flex items-center space-x-2">
          <button
            onClick={onLoadSample}
            disabled={isAnalyzing}
            className="flex items-center space-x-1.5 px-3 py-1.5 bg-slate-100 hover:bg-slate-200 text-slate-800 border border-slate-200 rounded-lg text-xs font-bold transition-colors"
          >
            <Sparkles className="w-3.5 h-3.5 text-orange-500" />
            <span>Load Demo Bundle</span>
          </button>
        </div>
      </div>

      {/* Drag & Drop Dropzone */}
      <div
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        onClick={() => fileInputRef.current?.click()}
        className={`relative border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-all duration-200 ${
          isDragOver
            ? 'border-blue-500 bg-blue-50/70 scale-[0.99]'
            : 'border-slate-300 hover:border-blue-400 bg-slate-50/50 hover:bg-blue-50/20'
        }`}
      >
        <input
          ref={fileInputRef}
          type="file"
          multiple
          onChange={handleFileChange}
          className="hidden"
          accept=".csv,.xlsx,.xls,.txt,.pdf,.jpg,.jpeg,.png,.twbx,.twb,.parquet,.json"
        />

        <div className="flex flex-col items-center justify-center space-y-3">
          <div className="w-12 h-12 rounded-2xl bg-blue-50 border border-blue-200 flex items-center justify-center text-blue-600 shadow-xs">
            <UploadCloud className="w-6 h-6" />
          </div>

          <div>
            <p className="text-sm font-bold text-slate-900">
              Drag & Drop files or PDFs here, or <span className="text-blue-600 underline underline-offset-4">browse</span>
            </p>
            <p className="text-xs text-slate-500 mt-1">
              Supports: <code className="text-slate-700 font-bold">CSV, XLSX, PDF, TXT, JPG, PNG, TWBX, JSON</code>
            </p>
          </div>

          <div className="flex flex-wrap items-center justify-center gap-2 pt-1">
            {['PDF Reports', 'Sensor Telemetry', 'Clinical Tabular', 'Symptom Trends', 'Satellite Tiles', 'Tableau Workbooks'].map((tag, i) => (
              <span key={i} className="text-[11px] px-2.5 py-0.5 rounded-full bg-white border border-slate-200 text-slate-600 font-medium">
                {tag}
              </span>
            ))}
          </div>
        </div>
      </div>

      {/* Uploaded Files Registry & Router Table */}
      {files.length > 0 && (
        <div className="mt-6 space-y-3">
          <div className="flex items-center justify-between text-xs font-bold text-slate-500 uppercase tracking-wider px-1">
            <span>Detected Category & Pipeline Assignment</span>
            <span>Status</span>
          </div>

          <div className="grid gap-2.5 max-h-60 overflow-y-auto pr-1">
            {files.map((file) => (
              <div
                key={file.id}
                className="flex items-center justify-between bg-white border border-slate-200 rounded-xl p-3 hover:border-blue-300 transition-all shadow-2xs"
              >
                <div className="flex items-center space-x-3 min-w-0">
                  <div className="p-2 rounded-lg bg-slate-50 border border-slate-200">
                    {getModalityIcon(file.modality)}
                  </div>
                  <div className="min-w-0">
                    <div className="flex items-center space-x-2">
                      <p className="text-sm font-bold text-slate-900 truncate">{file.name}</p>
                      <span className="text-[11px] text-slate-500 font-mono">
                        ({formatBytes(file.size)})
                      </span>
                    </div>
                    <div className="flex items-center space-x-2 mt-0.5">
                      <span className={`text-[10px] font-bold px-2 py-0.2 rounded-full border ${getModalityBadgeStyle(file.color)}`}>
                        {file.label}
                      </span>
                      <span className="text-[11px] text-slate-500 truncate">
                        ➔ Assigned: <strong className="text-slate-700">{file.pipeline}</strong>
                      </span>
                    </div>
                  </div>
                </div>

                <div className="flex items-center space-x-2">
                  <span className="flex items-center space-x-1 text-xs text-blue-700 bg-blue-50 border border-blue-200 px-2 py-0.5 rounded-md font-bold">
                    <CheckCircle2 className="w-3.5 h-3.5 text-blue-600" />
                    <span className="hidden sm:inline">Ingested</span>
                  </span>
                  <button
                    onClick={() => removeFile(file.id)}
                    className="p-1.5 text-slate-400 hover:text-rose-600 hover:bg-rose-50 rounded-lg transition-colors"
                    title="Remove file"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </div>
            ))}
          </div>

          {/* Trigger Analysis Button (Orange & Blue PowerBI Action) */}
          <div className="pt-3 flex flex-col sm:flex-row items-center justify-between gap-3 border-t border-slate-100 mt-4">
            <div className="text-xs text-slate-600">
              <span className="text-blue-600 font-bold">{files.length} Categories Loaded:</span> Ready for Divided Category Breakdown & PowerBI Combined Fusion.
            </div>

            <button
              onClick={onAnalyze}
              disabled={isAnalyzing || files.length === 0}
              className="w-full sm:w-auto px-6 py-2.5 bg-gradient-to-r from-blue-600 via-blue-700 to-orange-600 hover:from-blue-700 hover:to-orange-700 text-white font-extrabold text-xs uppercase tracking-wider rounded-xl shadow-md active:scale-98 transition-all flex items-center justify-center space-x-2 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <span>{isAnalyzing ? 'Executing Pipeline...' : 'Run Multimodal Pipeline'}</span>
              <ArrowRight className="w-4 h-4" />
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
