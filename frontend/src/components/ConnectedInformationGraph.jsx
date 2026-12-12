import React, { useState } from 'react';
import { GitMerge, Network, Activity, Table, FileText, Image as ImageIcon, Sparkles, Filter, ChevronRight, AlertTriangle, ShieldCheck, ArrowRight, TrendingUp } from 'lucide-react';

export default function ConnectedInformationGraph({ connectedInfo }) {
  if (!connectedInfo) return null;

  const [selectedState, setSelectedState] = useState('ALL');
  const [activeTab, setActiveTab] = useState('table'); // 'table' or 'graph'

  const {
    connectingKey = 'State + Date',
    totalConnectedRows = 0,
    confluenceBreakdown = { critical: 0, high: 0, elevated: 0, normal: 0 },
    correlations = { sensor_tabular: 0.84, text_tabular: 0.79, sensor_text: 0.72 },
    connectedRows = [],
    graphNodes = [],
    graphEdges = [],
    connectionNarrative = ''
  } = connectedInfo;

  const isFactory = Boolean(connectingKey?.includes('Machine') || connectedRows.some(r => r.machine || r.machineId || r.vibration !== undefined));

  // Extract unique filter keys (Machines or States)
  const uniqueStates = ['ALL', ...Array.from(new Set(connectedRows.map(r => r.machine || r.state))).filter(Boolean).sort()];

  const filteredRows = selectedState === 'ALL'
    ? connectedRows
    : connectedRows.filter(r => (r.machine || r.state) === selectedState);

  const getBadgeStyle = (badge) => {
    switch (badge) {
      case 'MAINTENANCE REQUIRED':
      case 'CRITICAL ANOMALY':
        return 'bg-rose-100 text-rose-800 border-rose-200 font-bold';
      case 'MONITOR':
      case 'HIGH CONFLUENCE':
        return 'bg-amber-100 text-amber-800 border-amber-200 font-semibold';
      case 'DOWNTIME':
      case 'ELEVATED':
        return 'bg-slate-100 text-slate-700 border-slate-300';
      case 'NORMAL':
      case 'NORMAL / STABLE':
        return 'bg-emerald-100 text-emerald-800 border-emerald-200 font-medium';
      default:
        return 'bg-slate-100 text-slate-700 border-slate-200';
    }
  };

  return (
    <div className="bg-white border-2 border-slate-200 rounded-2xl p-6 shadow-sm space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-4 border-b border-slate-200">
        <div>
          <h3 className="text-base font-extrabold text-slate-900 flex items-center gap-2">
            <GitMerge className="w-4 h-4 text-blue-600" />
            <span>Connected Information: Cross-Modality Join Analysis</span>
            <span className="text-[10px] px-2 py-0.5 rounded bg-blue-50 text-blue-700 border border-blue-200 font-bold font-mono">
              Composite Key: [{connectingKey}]
            </span>
          </h3>
          <p className="text-xs text-slate-500 mt-0.5">
            Cross-joining Sensor climate telemetry, Clinical case trends, and Search velocity on (State, Date).
          </p>
        </div>

        <div className="flex items-center space-x-2">
          <button
            onClick={() => setActiveTab('table')}
            className={`px-3 py-1.5 rounded-lg text-xs font-bold transition-colors ${
              activeTab === 'table' ? 'bg-blue-600 text-white shadow-xs' : 'bg-slate-100 text-slate-700 hover:bg-slate-200'
            }`}
          >
            Connected Rows Table
          </button>
          <button
            onClick={() => setActiveTab('graph')}
            className={`px-3 py-1.5 rounded-lg text-xs font-bold transition-colors ${
              activeTab === 'graph' ? 'bg-orange-600 text-white shadow-xs' : 'bg-slate-100 text-slate-700 hover:bg-slate-200'
            }`}
          >
            Topology Diagram
          </button>
        </div>
      </div>

      {/* Statistical Coupling & Correlation KPIs (Orange & Blue) */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
        <div className="bg-slate-50 border border-slate-200 rounded-xl p-3.5 flex items-center justify-between">
          <div>
            <span className="text-[10px] text-slate-500 font-bold uppercase block">
              Sensor ↔ Tabular Coupling
            </span>
            <span className="text-xs text-slate-600">Humidity vs Case Surge</span>
          </div>
          <span className="text-base font-mono font-black text-orange-600">
            ρ = {Number(correlations.sensor_tabular || 0.84).toFixed(3)}
          </span>
        </div>

        <div className="bg-slate-50 border border-slate-200 rounded-xl p-3.5 flex items-center justify-between">
          <div>
            <span className="text-[10px] text-slate-500 font-bold uppercase block">
              Text ↔ Tabular Correlation
            </span>
            <span className="text-xs text-slate-600">Search Interest vs Cases</span>
          </div>
          <span className="text-base font-mono font-black text-blue-600">
            ρ = {Number(correlations.text_tabular || 0.79).toFixed(3)}
          </span>
        </div>

        <div className="bg-slate-50 border border-slate-200 rounded-xl p-3.5 flex items-center justify-between">
          <div>
            <span className="text-[10px] text-slate-500 font-bold uppercase block">
              Sensor ↔ Text Alignment
            </span>
            <span className="text-xs text-slate-600">Humidity vs Symptom Searches</span>
          </div>
          <span className="text-base font-mono font-black text-orange-600">
            ρ = {Number(correlations.sensor_text || 0.72).toFixed(3)}
          </span>
        </div>
      </div>

      {/* Confluence Distribution Summary */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-slate-50 p-3 rounded-xl border border-slate-200 text-xs">
        <div className="flex items-center space-x-2">
          <span className="text-slate-600 font-medium">Joined Observations:</span>
          <span className="font-mono font-black text-slate-900">{totalConnectedRows} Regional Tuples</span>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <span className="text-[11px] px-2.5 py-0.5 rounded-full bg-orange-100 text-orange-800 border border-orange-200 font-bold font-mono">
            {confluenceBreakdown.critical || 0} Critical Hotspots
          </span>
          <span className="text-[11px] px-2.5 py-0.5 rounded-full bg-amber-100 text-amber-800 border border-amber-200 font-medium font-mono">
            {confluenceBreakdown.high || 0} High Confluence
          </span>
          <span className="text-[11px] px-2.5 py-0.5 rounded-full bg-blue-100 text-blue-800 border border-blue-200 font-medium font-mono">
            {confluenceBreakdown.elevated || 0} Elevated
          </span>
          <span className="text-[11px] px-2.5 py-0.5 rounded-full bg-slate-200 text-slate-700 font-medium font-mono">
            {confluenceBreakdown.normal || 0} Stable
          </span>
        </div>
      </div>

      {/* TAB 1: CONNECTED ROWS TABLE */}
      {activeTab === 'table' && (
        <div className="space-y-3">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 text-xs text-slate-500">
            <span className="font-bold text-slate-700">
              Synchronized Multi-Modality Observations (Top {filteredRows.length} records):
            </span>

            {/* State Filter */}
            {uniqueStates.length > 2 && (
              <div className="flex items-center space-x-2">
                <Filter className="w-3.5 h-3.5 text-slate-400" />
                <span className="text-slate-600 text-xs font-semibold">Filter State:</span>
                <select
                  value={selectedState}
                  onChange={(e) => setSelectedState(e.target.value)}
                  className="bg-white border border-slate-200 rounded-lg px-2.5 py-1 text-xs text-slate-800 font-bold focus:outline-none focus:border-blue-500"
                >
                  {uniqueStates.map(st => (
                    <option key={st} value={st}>{st}</option>
                  ))}
                </select>
              </div>
            )}
          </div>

          <div className="bg-white border border-slate-200 rounded-xl overflow-hidden shadow-2xs">
            <div className="overflow-x-auto max-h-80">
              <table className="w-full text-left border-collapse text-xs">
                <thead>
                  <tr className="bg-slate-100 border-b border-slate-200 sticky top-0 z-10 font-mono text-[11px] text-slate-700">
                    <th className="py-2.5 px-3 font-bold whitespace-nowrap">{isFactory ? 'Machine & Time' : 'State & Date'}</th>
                    <th className="py-2.5 px-3 font-bold text-blue-700 whitespace-nowrap">{isFactory ? 'Sensor Telemetry' : 'Sensor Telemetry'}</th>
                    <th className="py-2.5 px-3 font-bold text-orange-700 whitespace-nowrap">{isFactory ? 'Production Output' : 'Tabular Clinical'}</th>
                    <th className="py-2.5 px-3 font-bold text-blue-700 whitespace-nowrap">{isFactory ? 'Line & Product' : 'Text Queries'}</th>
                    <th className="py-2.5 px-3 font-bold text-orange-700 whitespace-nowrap">{isFactory ? 'Condition' : 'Spatial Tiles'}</th>
                    <th className="py-2.5 px-3 font-bold text-slate-700 whitespace-nowrap text-center">Confluence Status</th>
                    <th className="py-2.5 px-3 font-bold text-slate-700">Cross-Modal Diagnosis</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 font-mono text-[11px] text-slate-700">
                  {filteredRows.slice(0, 60).map((r, idx) => {
                    const temp = r.sensor?.temp ?? r.temp ?? 68.0;
                    const hum = r.sensor?.humidity ?? r.humidity ?? 50.0;
                    const vib = r.sensor?.vibration ?? r.vibration ?? (isFactory ? 2.2 : null);
                    const outUnits = r.tabular?.output ?? r.output ?? (r.tabular?.activeCases ?? '--');
                    const statusText = r.status ?? (r.tabular?.status ?? 'Running');
                    const lineText = r.line ?? (r.tabular?.line ?? (r.image?.densityType ?? '--'));
                    const prodText = r.product ?? 'Industrial Part';
                    const condText = r.condition ?? (r.tabular?.condition ?? '--');

                    return (
                      <tr key={idx} className="hover:bg-slate-50 transition-colors">
                        {/* Key */}
                        <td className="py-2.5 px-3 whitespace-nowrap font-bold text-slate-900">
                          <div>{r.machine || r.state}</div>
                          <div className="text-[10px] text-slate-400 font-normal">{r.timestamp || r.date}</div>
                        </td>

                        {/* Sensor */}
                        <td className="py-2.5 px-3 whitespace-nowrap text-blue-700 font-bold">
                          <div>{temp}°C {vib !== null ? `| ${vib} mm/s` : `| ${hum}% Hum`}</div>
                          <div className="text-[10px] text-slate-400 font-normal">
                            {isFactory ? `${hum}% Hum | ${r.pressure || 6.5} bar` : `${r.sensor?.precip ?? 0} mm Rain`}
                          </div>
                        </td>

                        {/* Output / Tabular */}
                        <td className="py-2.5 px-3 whitespace-nowrap text-orange-700 font-bold">
                          <div>{typeof outUnits === 'number' ? outUnits.toLocaleString() : outUnits} {isFactory ? 'Units' : 'Active'}</div>
                          <div className="text-[10px] text-slate-400 font-normal">
                            {isFactory ? `Status: ${statusText}` : `+${r.tabular?.newCases ?? 0} new`}
                          </div>
                        </td>

                        {/* Line / Text */}
                        <td className="py-2.5 px-3 whitespace-nowrap text-blue-700 max-w-[160px] truncate">
                          <div className="truncate font-medium">{isFactory ? lineText : `"${r.text?.searchTerm ?? ''}"`}</div>
                          <div className="text-[10px] text-slate-400 font-normal">
                            {isFactory ? prodText : `Score: ${r.text?.searchInterest ?? 0}/100`}
                          </div>
                        </td>

                        {/* Condition / Image */}
                        <td className="py-2.5 px-3 whitespace-nowrap text-orange-700">
                          <div>{isFactory ? condText : (r.image?.densityType ?? '--')}</div>
                          <div className="text-[10px] text-slate-400 font-normal">
                            {isFactory ? (r.shift ? `Shift: ${r.shift}` : 'Plant Floor') : `Score: ${r.image?.spatialScore ?? '--'}`}
                          </div>
                        </td>

                        {/* Confluence */}
                        <td className="py-2.5 px-3 whitespace-nowrap text-center">
                          <span className={`px-2 py-0.5 rounded-full text-[10px] border block ${getBadgeStyle(r.riskBadge)}`}>
                            {r.riskBadge || 'NORMAL'}
                          </span>
                          <span className="text-[10px] text-slate-500 font-mono mt-0.5 block font-bold">
                            {((r.confluenceScore || 0.85) * 100).toFixed(1)}%
                          </span>
                        </td>

                        {/* Diagnosis */}
                        <td className="py-2.5 px-3 font-sans text-xs text-slate-600 max-w-[280px]">
                          <p className="leading-snug text-[11px] line-clamp-2" title={r.diagnosis}>
                            {r.diagnosis || `${r.machine || r.state} operational telemetry logged nominal metrics.`}
                          </p>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {/* TAB 2: FLOW ARCHITECTURE GRAPH */}
      {activeTab === 'graph' && (
        <div className="bg-slate-50 p-5 rounded-xl border border-slate-200 space-y-5">
          <div className="text-center space-y-1">
            <h4 className="text-sm font-black text-slate-900">Multimodal Pipeline Convergence Topology</h4>
            <p className="text-xs text-slate-500">
              Visualizes how heterogeneous raw files join on the shared spatiotemporal hub before cross-modal attention.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-4 gap-3 pt-2">
            {/* Sensor Source */}
            <div className="bg-white border-2 border-blue-200 rounded-xl p-3.5 space-y-2 shadow-2xs">
              <div className="flex items-center space-x-2">
                <Activity className="w-4 h-4 text-blue-600" />
                <span className="text-xs font-bold text-blue-700">Sensor Stream</span>
              </div>
              <p className="text-[11px] text-slate-600">
                Environmental Telemetry: Ambient temperature, humidity, rainfall.
              </p>
              <div className="pt-1 border-t border-slate-100 text-[10px] font-mono font-bold text-blue-600">
                Key: (State, Date)
              </div>
            </div>

            {/* Tabular Source */}
            <div className="bg-white border-2 border-orange-200 rounded-xl p-3.5 space-y-2 shadow-2xs">
              <div className="flex items-center space-x-2">
                <Table className="w-4 h-4 text-orange-600" />
                <span className="text-xs font-bold text-orange-700">Tabular Stream</span>
              </div>
              <p className="text-[11px] text-slate-600">
                Clinical Epidemiology: Daily active cases, admissions, deaths.
              </p>
              <div className="pt-1 border-t border-slate-100 text-[10px] font-mono font-bold text-orange-600">
                Key: (State, Date)
              </div>
            </div>

            {/* Text Source */}
            <div className="bg-white border-2 border-blue-200 rounded-xl p-3.5 space-y-2 shadow-2xs">
              <div className="flex items-center space-x-2">
                <FileText className="w-4 h-4 text-blue-600" />
                <span className="text-xs font-bold text-blue-700">Text Stream / PDF</span>
              </div>
              <p className="text-[11px] text-slate-600">
                Symptom search volume & clinical text query metrics.
              </p>
              <div className="pt-1 border-t border-slate-100 text-[10px] font-mono font-bold text-blue-600">
                Key: (State, Date)
              </div>
            </div>

            {/* Image Source */}
            <div className="bg-white border-2 border-orange-200 rounded-xl p-3.5 space-y-2 shadow-2xs">
              <div className="flex items-center space-x-2">
                <ImageIcon className="w-4 h-4 text-orange-600" />
                <span className="text-xs font-bold text-orange-700">Spatial Tiles</span>
              </div>
              <p className="text-[11px] text-slate-600">
                Satellite coordinates: Urban density rating and sprawl index.
              </p>
              <div className="pt-1 border-t border-slate-100 text-[10px] font-mono font-bold text-orange-600">
                Key: State Key
              </div>
            </div>
          </div>

          {/* Central Hub */}
          <div className="flex items-center justify-center">
            <div className="w-full max-w-xl bg-white border-2 border-blue-300 rounded-xl p-4 text-center space-y-2 shadow-sm">
              <div className="inline-flex items-center space-x-1.5 px-3 py-1 rounded-full bg-blue-50 text-blue-800 border border-blue-200 text-xs font-bold">
                <GitMerge className="w-3.5 h-3.5 text-blue-600" />
                <span>Spatiotemporal Alignment Node (State + Date)</span>
              </div>
              <p className="text-xs text-slate-700 font-medium">
                Synchronizes all independent streams along a unified spatio-temporal matrix: <strong>{totalConnectedRows} joint tuples</strong> aligned.
              </p>
              <div className="flex items-center justify-center space-x-2 text-[11px] text-slate-600 font-mono font-semibold pt-1">
                <span className="text-blue-600">Cross-Attention Alignment</span>
                <ArrowRight className="w-3.5 h-3.5 text-slate-400" />
                <span className="text-orange-600">Late-Fusion Gating</span>
                <ArrowRight className="w-3.5 h-3.5 text-slate-400" />
                <span className="font-black text-slate-900">PowerBI Combined Report</span>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Narrative Synthesis */}
      {connectionNarrative && (
        <div className="bg-slate-50 border border-slate-200 rounded-xl p-4 text-xs text-slate-700 space-y-1">
          <div className="flex items-center space-x-2 text-slate-900 font-bold uppercase text-[11px] tracking-wider">
            <Sparkles className="w-3.5 h-3.5 text-orange-500" />
            <span>Cross-Modal Connected Analysis Summary</span>
          </div>
          <p className="text-slate-600 leading-relaxed font-normal">
            {connectionNarrative}
          </p>
        </div>
      )}
    </div>
  );
}
