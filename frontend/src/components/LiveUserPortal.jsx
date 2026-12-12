import React, { useState, useEffect, useRef } from 'react';
import { 
  Database, UploadCloud, Radio, RefreshCw, RotateCcw, CheckCircle2, AlertTriangle, 
  FileText, HardDrive, Shield, Sparkles, Zap, Activity, Clock, Layers, 
  ArrowUpRight, FolderSearch, Plus, Trash2, Eye, ExternalLink, Check, Bell
} from 'lucide-react';
import ConnectedColumnsVisualizer from './ConnectedColumnsVisualizer';
import GraphicalDataAnalyzer from './GraphicalDataAnalyzer';
import PowerBICombinedDashboard from './PowerBICombinedDashboard';

export default function LiveUserPortal({ user, onLogout, onOpenAuthModal }) {
  const [analysis, setAnalysis] = useState(null);
  const [dbStats, setDbStats] = useState(null);
  const [userFiles, setUserFiles] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isResetting, setIsResetting] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadStatus, setUploadStatus] = useState('');
  const [isSimulatingStream, setIsSimulatingStream] = useState(false);
  const [streamCount, setStreamCount] = useState(0);
  const [activeTab, setActiveTab] = useState('dashboard'); // 'dashboard' | 'paths' | 'files'

  // Watched Local File Paths state
  const [watchedPaths, setWatchedPaths] = useState([]);
  const [samplePaths, setSamplePaths] = useState([]);
  const [pathInput, setPathInput] = useState('');
  const [isAddingPath, setIsAddingPath] = useState(false);
  const [autoWatchEnabled, setAutoWatchEnabled] = useState(true);
  const [lastAutoUpdateMsg, setLastAutoUpdateMsg] = useState(null);
  const [isSimulatingFileEdit, setIsSimulatingFileEdit] = useState(false);

  const fileInputRef = useRef(null);
  const streamIntervalRef = useRef(null);
  const watchIntervalRef = useRef(null);

  const token = localStorage.getItem('user_token');

  // Fetch initial dashboard state from user's isolated database
  const fetchUserData = async () => {
    if (!token) return;
    setIsLoading(true);
    try {
      const res = await fetch('/api/user/dashboard-latest', {
        headers: { Authorization: `Bearer ${token}` }
      });
      if (res.status === 401) {
        onLogout();
        return;
      }
      if (res.ok) {
        const data = await res.json();
        setAnalysis(data.analysis);
        setDbStats(data.stats);
        setUserFiles(data.files || []);
      }
    } catch (err) {
      console.error('Failed to load user dashboard:', err);
    } finally {
      setIsLoading(false);
    }
  };

  // Fetch watched paths and sample dataset paths
  const fetchWatchedPaths = async () => {
    if (!token) return;
    try {
      const [wRes, sRes] = await Promise.all([
        fetch('/api/user/watched-paths', { headers: { Authorization: `Bearer ${token}` } }),
        fetch('/api/sample-paths')
      ]);
      if (wRes.ok) {
        const wData = await wRes.json();
        setWatchedPaths(wData.watchedPaths || []);
      }
      if (sRes.ok) {
        const sData = await sRes.json();
        setSamplePaths(sData.samplePaths || []);
      }
    } catch (err) {
      console.warn('Error fetching watched paths:', err);
    }
  };

  useEffect(() => {
    fetchUserData();
    fetchWatchedPaths();
  }, [user?.userId]);

  // Clean up streaming interval on unmount
  useEffect(() => {
    return () => {
      if (streamIntervalRef.current) clearInterval(streamIntervalRef.current);
      if (watchIntervalRef.current) clearInterval(watchIntervalRef.current);
    };
  }, []);

  // Background Auto-Watcher Loop: checks if any watched file was updated on disk
  useEffect(() => {
    if (!token || !autoWatchEnabled) {
      if (watchIntervalRef.current) clearInterval(watchIntervalRef.current);
      return;
    }

    const checkFileUpdates = async () => {
      try {
        const res = await fetch('/api/user/watched-paths/check-and-auto-analyze', {
          method: 'POST',
          headers: { Authorization: `Bearer ${token}` }
        });
        if (res.ok) {
          const data = await res.json();
          if (data.hasUpdates) {
            setAnalysis(data.analysis);
            if (data.stats) setDbStats(data.stats);
            if (data.watchedPaths) setWatchedPaths(data.watchedPaths);
            const timeStr = new Date().toLocaleTimeString();
            const names = (data.updatedFileNames || []).join(', ') || 'dataset';
            setLastAutoUpdateMsg(`Auto-analyzed updated file: ${names} at ${timeStr}`);
            setTimeout(() => setLastAutoUpdateMsg(null), 8000);
          }
        }
      } catch (err) {
        // quiet background poll
      }
    };

    watchIntervalRef.current = setInterval(checkFileUpdates, 3000);
    return () => {
      if (watchIntervalRef.current) clearInterval(watchIntervalRef.current);
    };
  }, [token, autoWatchEnabled]);

  // Register a new local file path
  const handleRegisterPath = async (pathsToRegister) => {
    const list = Array.isArray(pathsToRegister) ? pathsToRegister : [pathsToRegister];
    const cleaned = list.map((p) => p.trim()).filter(Boolean);
    if (cleaned.length === 0 || !token) return;

    setIsAddingPath(true);
    try {
      const res = await fetch('/api/user/watched-paths', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`
        },
        body: JSON.stringify({ paths: cleaned })
      });

      let data = null;
      try {
        data = await res.json();
      } catch (jsonErr) {
        const rawText = await res.text().catch(() => '');
        throw new Error(rawText || `Server returned error (${res.status})`);
      }

      if (!res.ok) {
        throw new Error(data?.detail || 'Failed to register path.');
      }

      setWatchedPaths(data.watchedPaths || []);
      if (data.analysis) setAnalysis(data.analysis);
      if (data.stats) setDbStats(data.stats);
      setPathInput('');

      const timeStr = new Date().toLocaleTimeString();
      setLastAutoUpdateMsg(`Registered & auto-analyzed ${data.addedPaths?.length || 1} path(s) at ${timeStr}`);
      setTimeout(() => setLastAutoUpdateMsg(null), 7000);

    } catch (err) {
      alert(`Path Error: ${err.message}`);
    } finally {
      setIsAddingPath(false);
    }
  };

  const handleRemoveWatchedPath = async (pathId) => {
    if (!token) return;
    try {
      const res = await fetch(`/api/user/watched-paths/${pathId}`, {
        method: 'DELETE',
        headers: { Authorization: `Bearer ${token}` }
      });
      if (res.ok) {
        const data = await res.json();
        const updated = data.watchedPaths || [];
        setWatchedPaths(updated);
        if (data.analysis) {
          setAnalysis(data.analysis);
        } else if (updated.length === 0 && userFiles.length === 0) {
          setAnalysis(null);
        }
        if (data.stats) setDbStats(data.stats);
      }
    } catch (err) {
      console.warn('Remove path error:', err);
    }
  };

  // Reset all user data: watched paths, uploaded files, analyses
  const handleResetData = async () => {
    if (!token) return;
    const confirmed = window.confirm(
      "Are you sure you want to reset all data?\n\nThis will remove all monitored file paths, uploaded datasets, and saved analysis snapshots from your dedicated database, returning to a clean empty state."
    );
    if (!confirmed) return;

    setIsResetting(true);
    try {
      const res = await fetch('/api/user/reset-data', {
        method: 'POST',
        headers: {
          Authorization: `Bearer ${token}`
        }
      });
      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.detail || 'Failed to reset data.');
      }
      setAnalysis(null);
      setUserFiles([]);
      setWatchedPaths([]);
      setStreamCount(0);
      if (data.stats) setDbStats(data.stats);
      setLastAutoUpdateMsg('All portal data, monitored paths, and analysis history have been reset.');
      setTimeout(() => setLastAutoUpdateMsg(null), 6000);
    } catch (err) {
      alert(`Reset Error: ${err.message}`);
    } finally {
      setIsResetting(false);
    }
  };

  // Simulate an external update to a watched file
  const handleSimulateFileEdit = async (targetFilePath = null) => {
    if (!token) return;
    setIsSimulatingFileEdit(true);
    try {
      const res = await fetch('/api/user/watched-paths/simulate-file-update', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`
        },
        body: JSON.stringify({ file_path: targetFilePath })
      });
      const data = await res.json();
      if (res.ok) {
        setLastAutoUpdateMsg(`Simulated external modification to file. Watcher is processing update...`);
        // Refresh paths
        fetchWatchedPaths();
      }
    } catch (err) {
      console.warn('Simulate edit error:', err);
    } finally {
      setIsSimulatingFileEdit(false);
    }
  };

  // Traditional File Drag & Drop Upload
  const handleFileUpload = async (files) => {
    if (!files || files.length === 0 || !token) return;

    setIsUploading(true);
    setUploadStatus('Ingesting into private user storage...');

    try {
      const formData = new FormData();
      Array.from(files).forEach((f) => {
        formData.append('files', f);
      });

      setUploadStatus('Cataloging in isolated SQLite database...');

      const res = await fetch('/api/user/upload-and-auto-analyze', {
        method: 'POST',
        headers: { Authorization: `Bearer ${token}` },
        body: formData
      });

      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || 'Auto-analysis pipeline failed.');
      }

      setUploadStatus('Running cross-modal fusion & updating dashboard...');

      const data = await res.json();
      setAnalysis(data.analysis);
      setDbStats(data.stats);
      setUserFiles(data.files || []);
      setUploadStatus('Analysis complete! Dashboard updated in real-time.');

      setTimeout(() => {
        setUploadStatus('');
      }, 3000);

    } catch (err) {
      alert(`Upload & Analysis Error: ${err.message}`);
      setUploadStatus('');
    } finally {
      setIsUploading(false);
      if (fileInputRef.current) fileInputRef.current.value = '';
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      handleFileUpload(e.dataTransfer.files);
    }
  };

  const handleDragOver = (e) => {
    e.preventDefault();
  };

  // Live IoT telemetry streaming simulation
  const injectSingleTelemetry = async () => {
    if (!token) return;
    try {
      const temp = Number((20 + Math.random() * 8).toFixed(1));
      const hum = Number((75 + Math.random() * 15).toFixed(1));
      const active = Math.floor(350 + Math.random() * 300);
      const search = Math.floor(50 + Math.random() * 45);

      const res = await fetch('/api/user/simulate-live-stream', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`
        },
        body: JSON.stringify({
          state: 'Maharashtra',
          temperature: temp,
          humidity: hum,
          active_cases: active,
          search_interest: search
        })
      });

      if (res.ok) {
        const data = await res.json();
        setDbStats(data.stats);
        setStreamCount((prev) => prev + 1);
      }
    } catch (err) {
      console.warn('Telemetry injection error:', err);
    }
  };

  const toggleAutoStreaming = () => {
    if (isSimulatingStream) {
      clearInterval(streamIntervalRef.current);
      streamIntervalRef.current = null;
      setIsSimulatingStream(false);
    } else {
      setIsSimulatingStream(true);
      injectSingleTelemetry();
      streamIntervalRef.current = setInterval(() => {
        injectSingleTelemetry();
      }, 3000);
    }
  };

  return (
    <div className="space-y-6 animate-in fade-in duration-300">
      {/* Top Banner: User Database Isolation & Live Metrics */}
      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
        <div className="p-5 bg-gradient-to-r from-slate-900 via-blue-950 to-slate-900 text-white flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div className="flex items-start space-x-3.5">
            <div className="p-3 bg-blue-600/30 rounded-xl border border-blue-400/40 text-blue-300">
              <Database className="w-6 h-6" />
            </div>
            <div>
              <div className="flex items-center space-x-2">
                <h2 className="text-lg font-bold text-white font-display tracking-tight">
                  {user.fullName || user.email}&apos;s Dedicated Portal
                </h2>
                <span className="inline-flex items-center space-x-1 px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">
                  <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse"></span>
                  <span>Isolated DB Active</span>
                </span>
              </div>
              <p className="text-xs text-slate-300 mt-0.5 font-mono">
                {user.email} &bull; {user.organization || 'Research Unit'} &bull; Role: {user.role || 'Analyst'}
              </p>
            </div>
          </div>

          {/* Quick Actions in Header */}
          <div className="flex items-center space-x-2.5">
            <button
              onClick={fetchUserData}
              className="px-3 py-1.5 bg-white/90 hover:bg-white text-slate-800 border border-slate-200 rounded-lg text-xs font-semibold flex items-center space-x-1.5 transition shadow-2xs"
              title="Refresh latest snapshot from database"
            >
              <RefreshCw className={`w-3.5 h-3.5 ${isLoading ? 'animate-spin' : ''}`} />
              <span>Sync DB</span>
            </button>
            <button
              onClick={handleResetData}
              disabled={isResetting}
              className="px-3 py-1.5 bg-rose-50 hover:bg-rose-100 text-rose-700 border border-rose-200 rounded-lg text-xs font-semibold flex items-center space-x-1.5 transition disabled:opacity-50 shadow-2xs"
              title="Reset all watched paths, uploaded datasets, and analysis snapshots"
            >
              <RotateCcw className={`w-3.5 h-3.5 text-rose-500 ${isResetting ? 'animate-spin' : ''}`} />
              <span>{isResetting ? 'Resetting...' : 'Reset Data'}</span>
            </button>
            <button
              onClick={onLogout}
              className="px-3 py-1.5 bg-white/80 hover:bg-white text-slate-700 hover:text-slate-900 border border-slate-200 rounded-lg text-xs font-semibold transition shadow-2xs"
            >
              Sign Out
            </button>
          </div>
        </div>

        {/* Database Metric Badges Bar */}
        <div className="grid grid-cols-2 sm:grid-cols-4 divide-x divide-slate-100 bg-slate-50/70 border-t border-slate-200 text-xs">
          <div className="p-3.5 flex items-center space-x-3">
            <HardDrive className="w-4 h-4 text-blue-600 shrink-0" />
            <div className="truncate">
              <span className="block text-slate-500 text-[10px] uppercase font-bold tracking-wider">Database Location</span>
              <span className="font-mono font-semibold text-slate-800 truncate block text-[11px]" title={dbStats?.fullPath || ''}>
                {dbStats?.dbName || `user_${user.userId?.slice(0, 8)}.db`}
              </span>
            </div>
          </div>

          <div className="p-3.5 flex items-center space-x-3">
            <FolderSearch className="w-4 h-4 text-orange-600 shrink-0" />
            <div>
              <span className="block text-slate-500 text-[10px] uppercase font-bold tracking-wider">Monitored File Paths</span>
              <span className="font-bold text-slate-800 text-sm">
                {watchedPaths.length} path(s) live
              </span>
            </div>
          </div>

          <div className="p-3.5 flex items-center space-x-3">
            <Activity className="w-4 h-4 text-blue-600 shrink-0" />
            <div>
              <span className="block text-slate-500 text-[10px] uppercase font-bold tracking-wider">Analysis Snapshots</span>
              <span className="font-bold text-slate-800 text-sm">
                {dbStats?.analysesCount ?? (analysis ? 1 : 0)} saved
              </span>
            </div>
          </div>

          <div className="p-3.5 flex items-center space-x-3">
            <Radio className={`w-4 h-4 shrink-0 ${autoWatchEnabled ? 'text-emerald-500 animate-pulse' : 'text-slate-400'}`} />
            <div>
              <span className="block text-slate-500 text-[10px] uppercase font-bold tracking-wider">Live Path Auto-Watcher</span>
              <span className="font-bold text-slate-800 text-sm">
                {autoWatchEnabled ? 'Active (every 3s)' : 'Paused'}
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Real-time Toast Banner when Live Update is Detected */}
      {lastAutoUpdateMsg && (
        <div className="p-3.5 bg-gradient-to-r from-emerald-50 to-blue-50 border border-emerald-300 rounded-xl flex items-center justify-between text-xs font-semibold text-emerald-900 shadow-xs animate-in slide-in-from-top duration-300">
          <div className="flex items-center space-x-2.5">
            <span className="w-2 h-2 rounded-full bg-emerald-500 animate-ping"></span>
            <Sparkles className="w-4 h-4 text-emerald-600" />
            <span>{lastAutoUpdateMsg}</span>
          </div>
          <span className="px-2 py-0.5 rounded bg-emerald-200/60 text-[10px] font-mono font-bold uppercase tracking-wider">
            Zero-Click Live Sync
          </span>
        </div>
      )}

      {/* PRIMARY FEATURE: REGISTER LOCAL FILE PATHS FOR AUTOMATIC MONITORING & ANALYSIS */}
      <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-xs space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-100 pb-3">
          <div className="flex items-center space-x-2.5">
            <div className="p-2 bg-blue-100 text-blue-700 rounded-xl">
              <FolderSearch className="w-5 h-5" />
            </div>
            <div>
              <h3 className="text-base font-bold text-slate-900 font-display">
                Upload / Register Local File Paths &bull; Auto-Sync Watcher
              </h3>
              <p className="text-xs text-slate-500">
                Enter local dataset or sensor log paths. As soon as the file data updates on your system, the portal automatically takes the new data and updates the dashboard.
              </p>
            </div>
          </div>

          <div className="flex items-center space-x-2">
            <button
              onClick={() => setAutoWatchEnabled(!autoWatchEnabled)}
              className={`px-3 py-1.5 rounded-lg text-xs font-bold transition flex items-center space-x-1.5 border ${
                autoWatchEnabled 
                  ? 'bg-emerald-50 text-emerald-700 border-emerald-300' 
                  : 'bg-slate-100 text-slate-600 border-slate-300'
              }`}
            >
              <Radio className={`w-3.5 h-3.5 ${autoWatchEnabled ? 'animate-pulse text-emerald-600' : ''}`} />
              <span>{autoWatchEnabled ? 'Auto-Watch ON (3s)' : 'Auto-Watch Paused'}</span>
            </button>

            <button
              onClick={() => handleSimulateFileEdit()}
              disabled={isSimulatingFileEdit}
              className="px-3 py-1.5 bg-orange-50 hover:bg-orange-100 text-orange-800 border border-orange-200 rounded-lg text-xs font-bold transition flex items-center space-x-1.5"
              title="Appends new live record to watched file to test automatic update detection"
            >
              <Zap className="w-3.5 h-3.5 text-orange-600" />
              <span>Simulate File Update</span>
            </button>
          </div>
        </div>

        {/* Path Input Form */}
        <div className="flex flex-col sm:flex-row gap-2">
          <div className="relative flex-1">
            <FolderSearch className="absolute left-3.5 top-3 w-4 h-4 text-slate-400" />
            <input
              type="text"
              value={pathInput}
              onChange={(e) => setPathInput(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter') {
                  e.preventDefault();
                  handleRegisterPath(pathInput);
                }
              }}
              placeholder="Paste absolute file path or directory (e.g. E:\data\sensor.csv or dataset\SENSOR-COVID.csv)"
              className="w-full pl-10 pr-4 py-2.5 text-xs bg-slate-50 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-600 font-mono transition"
            />
          </div>
          <button
            onClick={() => handleRegisterPath(pathInput)}
            disabled={isAddingPath || !pathInput.trim()}
            className="px-5 py-2.5 bg-gradient-to-r from-blue-600 to-blue-700 hover:from-blue-700 hover:to-blue-800 text-white rounded-xl text-xs font-bold transition shadow-xs flex items-center justify-center space-x-1.5 disabled:opacity-50 shrink-0"
          >
            <Plus className="w-4 h-4" />
            <span>{isAddingPath ? 'Registering & Analyzing...' : 'Register Path & Auto-Analyze'}</span>
          </button>
        </div>

        {/* Quick Add Sample Path Presets */}
        {samplePaths.length > 0 && (
          <div className="pt-1">
            <span className="text-[11px] font-bold text-slate-500 uppercase tracking-wider block mb-2">
              Quick-Add Sample Dataset Paths (1-Click Test):
            </span>
            <div className="flex flex-wrap gap-2">
              {samplePaths.map((sp, idx) => (
                <button
                  key={idx}
                  onClick={() => handleRegisterPath(sp.absolutePath)}
                  className="px-2.5 py-1.5 bg-slate-100 hover:bg-blue-50 hover:border-blue-300 border border-slate-200 text-slate-700 hover:text-blue-700 rounded-lg text-xs font-medium font-mono transition flex items-center space-x-1.5"
                  title={sp.absolutePath}
                >
                  <span className="w-2 h-2 rounded-full bg-blue-500"></span>
                  <span>{sp.filename}</span>
                  <span className="text-[10px] text-slate-400">({sp.modality})</span>
                  <Plus className="w-3 h-3 text-slate-400" />
                </button>
              ))}
            </div>
          </div>
        )}

        {/* Active Watched Paths Registry Table */}
        {watchedPaths.length > 0 && (
          <div className="pt-2 border-t border-slate-100">
            <div className="flex items-center justify-between mb-2">
              <span className="text-xs font-bold text-slate-700 uppercase tracking-wider">
                Currently Monitored Paths ({watchedPaths.length})
              </span>
              <div className="flex items-center space-x-3">
                <span className="text-[11px] text-slate-400 hidden sm:inline">
                  Watcher triggers automatic re-analysis whenever modified timestamp changes
                </span>
                <button
                  onClick={handleResetData}
                  disabled={isResetting}
                  className="px-2 py-1 bg-rose-50 hover:bg-rose-100 text-rose-600 border border-rose-200 rounded text-xs font-semibold flex items-center space-x-1 transition disabled:opacity-50"
                  title="Clear all monitored paths & reset portal data"
                >
                  <RotateCcw className="w-3 h-3 text-rose-500" />
                  <span>Reset All Data</span>
                </button>
              </div>
            </div>

            <div className="overflow-x-auto rounded-xl border border-slate-200">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-slate-200 bg-slate-50/80 text-slate-600 font-bold uppercase text-[10px] tracking-wider">
                    <th className="py-2.5 px-3">Status</th>
                    <th className="py-2.5 px-3">File Name & Path</th>
                    <th className="py-2.5 px-3">Modality</th>
                    <th className="py-2.5 px-3">Size</th>
                    <th className="py-2.5 px-3">Last Analyzed</th>
                    <th className="py-2.5 px-3 text-right">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {watchedPaths.map((wp) => (
                    <tr key={wp.id} className="hover:bg-slate-50/60 transition">
                      <td className="py-2.5 px-3">
                        <span className={`inline-flex items-center space-x-1 px-2 py-0.5 rounded-full text-[10px] font-bold border ${
                          wp.exists 
                            ? 'bg-emerald-50 text-emerald-700 border-emerald-200' 
                            : 'bg-red-50 text-red-700 border-red-200'
                        }`}>
                          <span className={`w-1.5 h-1.5 rounded-full ${wp.exists ? 'bg-emerald-500 animate-pulse' : 'bg-red-500'}`}></span>
                          <span>{wp.exists ? 'Watching' : 'Missing'}</span>
                        </span>
                      </td>
                      <td className="py-2.5 px-3 font-mono">
                        <div className="font-bold text-slate-800 text-xs">{wp.filename}</div>
                        <div className="text-[11px] text-slate-400 truncate max-w-md" title={wp.filePath}>
                          {wp.filePath}
                        </div>
                      </td>
                      <td className="py-2.5 px-3">
                        <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-blue-100 text-blue-800 border border-blue-200 uppercase">
                          {wp.modality}
                        </span>
                      </td>
                      <td className="py-2.5 px-3 font-mono text-slate-600">
                        {wp.currentSize ? `${(wp.currentSize / 1024).toFixed(1)} KB` : '-'}
                      </td>
                      <td className="py-2.5 px-3 font-mono text-slate-500 text-[11px]">
                        {wp.lastAnalyzedAt ? new Date(wp.lastAnalyzedAt).toLocaleTimeString() : 'Pending'}
                      </td>
                      <td className="py-2.5 px-3 text-right space-x-1.5">
                        <button
                          onClick={() => handleSimulateFileEdit(wp.filePath)}
                          className="px-2 py-1 bg-slate-100 hover:bg-orange-100 hover:text-orange-700 border border-slate-200 rounded text-[11px] font-semibold transition"
                          title="Simulate updating this file"
                        >
                          Modify
                        </button>
                        <button
                          onClick={() => handleRemoveWatchedPath(wp.id)}
                          className="p-1 text-slate-400 hover:text-red-600 hover:bg-red-50 border border-slate-200 rounded transition"
                          title="Remove from watch list"
                        >
                          <Trash2 className="w-3.5 h-3.5" />
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>

      {/* Traditional Upload Dropzone & Streaming Controller */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
        {/* Upload Dropzone */}
        <div 
          onDrop={handleDrop}
          onDragOver={handleDragOver}
          onClick={() => fileInputRef.current?.click()}
          className={`lg:col-span-2 relative group cursor-pointer border-2 border-dashed rounded-2xl p-6 transition-all duration-200 flex flex-col items-center justify-center text-center ${
            isUploading 
              ? 'border-blue-500 bg-blue-50/50 ring-4 ring-blue-500/10' 
              : 'border-slate-300 hover:border-blue-500 bg-white hover:bg-blue-50/20'
          }`}
        >
          <input
            type="file"
            multiple
            ref={fileInputRef}
            onChange={(e) => handleFileUpload(e.target.files)}
            className="hidden"
          />

          <div className="w-12 h-12 rounded-xl bg-gradient-to-tr from-blue-600 to-orange-500 flex items-center justify-center text-white shadow-md group-hover:scale-105 transition-transform mb-2.5">
            <UploadCloud className="w-6 h-6" />
          </div>

          <h3 className="text-sm font-bold text-slate-800 font-display">
            {isUploading ? 'Automatic Ingestion & Analysis in Progress...' : 'Or Drag & Drop Physical Files to Upload'}
          </h3>
          <p className="text-xs text-slate-500 mt-1 max-w-md">
            CSV, Excel, PDF, JSON, Sensor log, or Tableau workbook. Saved directly to your isolated database.
          </p>

          {uploadStatus ? (
            <div className="mt-3 px-3.5 py-1.5 rounded-full bg-blue-100 text-blue-800 border border-blue-200 text-xs font-semibold flex items-center space-x-2 animate-pulse">
              <RefreshCw className="w-3.5 h-3.5 animate-spin" />
              <span>{uploadStatus}</span>
            </div>
          ) : (
            <div className="mt-2.5 flex items-center space-x-2 text-[11px] text-slate-400 font-medium">
              <span className="px-2 py-0.5 rounded bg-slate-100 text-slate-600 border border-slate-200 font-mono">
                No manual click needed
              </span>
              <span>&bull;</span>
              <span>Auto-executes multimodal fusion</span>
            </div>
          )}
        </div>

        {/* Live IoT Telemetry Simulator */}
        <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-xs flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-3">
              <div className="flex items-center space-x-2">
                <Radio className={`w-4 h-4 ${isSimulatingStream ? 'text-emerald-500 animate-pulse' : 'text-blue-600'}`} />
                <h4 className="text-sm font-bold text-slate-800">Edge IoT Packet Stream</h4>
              </div>
              <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full border ${
                isSimulatingStream 
                  ? 'bg-emerald-50 text-emerald-700 border-emerald-200' 
                  : 'bg-slate-100 text-slate-600 border-slate-200'
              }`}>
                {isSimulatingStream ? 'Active Stream' : 'Idle'}
              </span>
            </div>

            <p className="text-xs text-slate-600 leading-relaxed">
              Inject live sensor packets into your isolated database table (<code className="font-mono text-[11px] bg-slate-100 px-1 py-0.5 rounded text-blue-700">live_telemetry</code>) at 3-second intervals.
            </p>

            <div className="mt-3 p-2.5 rounded-xl bg-slate-50 border border-slate-200 text-xs space-y-1">
              <div className="flex justify-between text-slate-600">
                <span>Database:</span>
                <span className="font-mono font-bold text-slate-800">{dbStats?.dbName || 'user.db'}</span>
              </div>
              <div className="flex justify-between text-slate-600">
                <span>Packets Ingested:</span>
                <span className="font-bold text-slate-800">{(dbStats?.telemetryPacketsCount ?? 0) + streamCount}</span>
              </div>
            </div>
          </div>

          <div className="mt-4 pt-3 border-t border-slate-100 flex items-center space-x-2">
            <button
              onClick={toggleAutoStreaming}
              className={`flex-1 py-2 px-3 rounded-lg text-xs font-bold transition-all shadow-xs flex items-center justify-center space-x-1.5 ${
                isSimulatingStream
                  ? 'bg-red-600 hover:bg-red-700 text-white'
                  : 'bg-gradient-to-r from-blue-600 to-blue-700 hover:from-blue-700 hover:to-blue-800 text-white'
              }`}
            >
              <Zap className="w-3.5 h-3.5" />
              <span>{isSimulatingStream ? 'Stop Live Feed' : 'Start Live Stream'}</span>
            </button>
            <button
              onClick={injectSingleTelemetry}
              className="py-2 px-3 bg-slate-100 hover:bg-slate-200 border border-slate-200 rounded-lg text-xs font-bold text-slate-700 transition"
              title="Push single telemetry packet"
            >
              +1 Packet
            </button>
          </div>
        </div>
      </div>

      {/* Navigation Sub-Tabs */}
      <div className="flex items-center space-x-2 border-b border-slate-200 pb-2">
        <button
          onClick={() => setActiveTab('dashboard')}
          className={`px-4 py-2 text-xs font-bold rounded-lg transition ${
            activeTab === 'dashboard'
              ? 'bg-blue-600 text-white shadow-xs'
              : 'text-slate-600 hover:text-slate-900 hover:bg-slate-100'
          }`}
        >
          Auto-Updated Dashboard
        </button>
        <button
          onClick={() => setActiveTab('files')}
          className={`px-4 py-2 text-xs font-bold rounded-lg transition ${
            activeTab === 'files'
              ? 'bg-blue-600 text-white shadow-xs'
              : 'text-slate-600 hover:text-slate-900 hover:bg-slate-100'
          }`}
        >
          Cataloged Uploads ({userFiles.length})
        </button>
      </div>

      {/* Tab 1: Dashboard View */}
      {activeTab === 'dashboard' && (
        <div className="space-y-6">
          {analysis && (userFiles.length > 0 || watchedPaths.length > 0) ? (
            <>
              {/* Connected Columns Distribution: Bar Chart & Pie Chart */}
              <ConnectedColumnsVisualizer analysis={analysis} />

              {/* 14-Graph Multimodal Deep Visualizer */}
              <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-xs">
                <div className="flex items-center justify-between mb-4">
                  <div className="flex items-center space-x-2">
                    <div className="p-1.5 bg-blue-100 text-blue-700 rounded-lg">
                      <Activity className="w-4 h-4" />
                    </div>
                    <div>
                      <h3 className="text-sm font-bold text-slate-900">
                        14-Graph Multimodal Analysis Suite
                      </h3>
                      <p className="text-xs text-slate-500">
                        Visualizing synthesized data from your isolated database & watched file paths
                      </p>
                    </div>
                  </div>
                  <span className="px-2.5 py-1 rounded-full text-[11px] font-bold bg-orange-100 text-orange-800 border border-orange-200">
                    Live Synced
                  </span>
                </div>
                <GraphicalDataAnalyzer analysis={analysis} />
              </div>

              {/* Unified PowerBI Executive Dashboard */}
              <PowerBICombinedDashboard analysis={analysis} />
            </>
          ) : (
            <div className="p-12 text-center bg-white rounded-2xl border border-slate-200 shadow-xs space-y-3">
              <FolderSearch className="w-12 h-12 text-blue-500 mx-auto" />
              <h3 className="text-base font-bold text-slate-800 font-display">
                No Datasets Uploaded or Watched Yet
              </h3>
              <p className="text-xs text-slate-500 max-w-md mx-auto leading-relaxed">
                Your dedicated database (<code className="font-mono text-xs bg-slate-100 px-1 py-0.5 rounded text-blue-700">{dbStats?.dbName || 'user.db'}</code>) is waiting for data.
                Enter a local file path above or drag &amp; drop files to automatically run multimodal analysis. No mock or pre-built data is shown until you upload your datasets.
              </p>
            </div>
          )}
        </div>
      )}

      {/* Tab 2: Cataloged User Files in User DB */}
      {activeTab === 'files' && (
        <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-xs">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="text-sm font-bold text-slate-900">
                User Database File Registry (<code className="font-mono text-xs">{dbStats?.dbName}</code>)
              </h3>
              <p className="text-xs text-slate-500">
                All records stored with cryptographic isolation in your dedicated SQLite database
              </p>
            </div>
            <span className="text-xs font-mono font-semibold text-slate-600 bg-slate-100 px-3 py-1 rounded-lg border border-slate-200">
              Total: {userFiles.length} file(s)
            </span>
          </div>

          {userFiles.length === 0 ? (
            <div className="p-8 text-center text-slate-500 text-xs">
              No physical uploads in database yet. Files added via local paths are listed in the &ldquo;Monitored Paths&rdquo; section above.
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-slate-200 bg-slate-50 text-slate-600 font-bold uppercase text-[10px] tracking-wider">
                    <th className="py-3 px-4">Filename</th>
                    <th className="py-3 px-4">Modality</th>
                    <th className="py-3 px-4">Rows</th>
                    <th className="py-3 px-4">Size</th>
                    <th className="py-3 px-4">Quality Score</th>
                    <th className="py-3 px-4">Uploaded Timestamp</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {userFiles.map((file, idx) => (
                    <tr key={file.id || idx} className="hover:bg-slate-50/80 transition">
                      <td className="py-3 px-4 font-semibold text-slate-800 flex items-center space-x-2">
                        <FileText className="w-4 h-4 text-blue-600" />
                        <span>{file.name || file.filename}</span>
                      </td>
                      <td className="py-3 px-4">
                        <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-blue-100 text-blue-800 border border-blue-200 uppercase">
                          {file.modality}
                        </span>
                      </td>
                      <td className="py-3 px-4 font-mono text-slate-700">
                        {file.rows?.toLocaleString() || '-'}
                      </td>
                      <td className="py-3 px-4 font-mono text-slate-500">
                        {(file.size / 1024).toFixed(1)} KB
                      </td>
                      <td className="py-3 px-4">
                        <span className="font-bold text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200">
                          {file.quality || 99.0}%
                        </span>
                      </td>
                      <td className="py-3 px-4 font-mono text-slate-500 text-[11px]">
                        {file.uploadedAt ? new Date(file.uploadedAt).toLocaleString() : 'Recent'}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
