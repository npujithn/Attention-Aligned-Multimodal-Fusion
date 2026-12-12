import React, { useState, useMemo } from 'react';
import { 
  BarChart3, PieChart as PieIcon, GitMerge, Layers, 
  Activity, CheckCircle2, Filter, Sparkles, ArrowRight, Table,
  TrendingUp, Hash, Calendar, Tag, AlertCircle
} from 'lucide-react';

export default function ConnectedColumnsVisualizer({ analysis }) {
  if (!analysis) return null;

  // Extract all rows from the dataset (zero mock fallbacks)
  const rows = useMemo(() => {
    if (Array.isArray(analysis.connectedInformation?.connectedRows)) {
      return analysis.connectedInformation.connectedRows;
    }
    if (Array.isArray(analysis.rawRecords)) {
      return analysis.rawRecords;
    }
    return [];
  }, [analysis]);

  // Color palette for charts
  const COLOR_PALETTE = [
    '#2563eb', // Blue 600
    '#ea580c', // Orange 600
    '#10b981', // Emerald 500
    '#8b5cf6', // Purple 500
    '#06b6d4', // Cyan 500
    '#f59e0b', // Amber 500
    '#ec4899', // Pink 500
    '#14b8a6', // Teal 500
    '#6366f1', // Indigo 500
    '#64748b'  // Slate 500
  ];

  // Excluded internal object or diagnostic metadata keys
  const EXCLUDED_KEYS = useMemo(() => new Set([
    'sensor', 'tabular', 'text', 'image', 'diagnosis', 
    'confluenceScore', 'riskBadge', 'badgeColor'
  ]), []);

  // 1. AUTOMATIC COLUMN & DATA TYPE DISCOVERY ENGINE
  const columnTypes = useMemo(() => {
    if (!rows.length) return [];

    // Collect all unique column names present across rows
    const allKeys = Array.from(new Set(rows.flatMap(r => Object.keys(r))))
      .filter(k => !EXCLUDED_KEYS.has(k));

    return allKeys.map(col => {
      const values = rows
        .map(r => r[col])
        .filter(v => v !== null && v !== undefined && v !== '');

      if (!values.length) {
        return {
          id: col,
          label: formatColumnLabel(col),
          type: 'categorical',
          uniqueCount: 0,
          numericRatio: 0
        };
      }

      // Check numeric
      const numericCount = values.filter(v => typeof v === 'number' || (!isNaN(Number(v)) && !isNaN(parseFloat(v)))).length;
      const isNumeric = numericCount / values.length >= 0.8;

      // Check date (e.g. YYYY-MM-DD or parseable ISO date)
      const dateCount = values.filter(v => {
        const s = String(v).trim();
        return /^\d{4}[-/]\d{2}/.test(s) && !isNaN(Date.parse(s));
      }).length;
      const isDate = dateCount / values.length >= 0.8;

      const uniqueSet = new Set(values.map(String));
      const uniqueCount = uniqueSet.size;

      // A discrete numeric column with <= 6 distinct values (e.g. 0/1 flag, rating 1-5) acts like a category
      let detectedType = 'categorical';
      if (isDate) {
        detectedType = 'date';
      } else if (isNumeric && uniqueCount > 8) {
        detectedType = 'numeric';
      } else if (isNumeric && uniqueCount <= 8) {
        detectedType = 'discrete_numeric';
      }

      return {
        id: col,
        label: formatColumnLabel(col),
        type: detectedType,
        uniqueCount,
        validCount: values.length,
        isNumeric
      };
    });
  }, [rows, EXCLUDED_KEYS]);

  // Selected column state
  const [selectedColumnId, setSelectedColumnId] = useState(null);
  const [hoveredSlice, setHoveredSlice] = useState(null);

  // Default selection: pick first column that has multiple categories or values
  const activeColumn = useMemo(() => {
    if (!columnTypes.length) return null;
    const existing = columnTypes.find(c => c.id === selectedColumnId);
    if (existing) return existing;

    // Preference: categorical/discrete with 2 to 12 unique values (e.g. Machine, Line, Status, Category)
    const preferred = columnTypes.find(c => (c.type === 'categorical' || c.type === 'discrete_numeric') && c.uniqueCount >= 2 && c.uniqueCount <= 15);
    return preferred || columnTypes[0];
  }, [columnTypes, selectedColumnId]);

  // 2. DYNAMIC AGGREGATION ENGINE (Calculated 100% from actual rows)
  const columnData = useMemo(() => {
    if (!rows.length || !activeColumn) {
      return {
        totalRecords: 0,
        validRecords: 0,
        items: [],
        stats: null
      };
    }

    const colId = activeColumn.id;
    const rawValues = rows
      .map(r => r[colId])
      .filter(v => v !== null && v !== undefined && v !== '');

    const validCount = rawValues.length;
    if (!validCount) {
      return {
        totalRecords: rows.length,
        validRecords: 0,
        items: [],
        stats: null
      };
    }

    let items = [];
    let stats = null;

    if (activeColumn.type === 'categorical' || activeColumn.type === 'discrete_numeric') {
      // Categorical Frequency Aggregation
      const freq = {};
      rawValues.forEach(val => {
        const key = String(val).trim();
        freq[key] = (freq[key] || 0) + 1;
      });

      const sortedEntries = Object.entries(freq).sort((a, b) => b[1] - a[1]);
      
      // If there are more than 12 categories, keep top 10 and group the rest into "Other"
      let displayEntries = sortedEntries;
      let otherCount = 0;
      if (sortedEntries.length > 12) {
        displayEntries = sortedEntries.slice(0, 10);
        otherCount = sortedEntries.slice(10).reduce((sum, e) => sum + e[1], 0);
      }

      items = displayEntries.map(([name, count], idx) => ({
        name,
        count,
        pct: Number(((count / validCount) * 100).toFixed(1)),
        color: COLOR_PALETTE[idx % COLOR_PALETTE.length]
      }));

      if (otherCount > 0) {
        items.push({
          name: `Other (${sortedEntries.length - 10} categories)`,
          count: otherCount,
          pct: Number(((otherCount / validCount) * 100).toFixed(1)),
          color: '#94a3b8'
        });
      }

      stats = {
        type: 'categorical',
        uniqueCategories: sortedEntries.length,
        dominantCategory: sortedEntries[0][0],
        dominantCount: sortedEntries[0][1],
        dominantPct: Number(((sortedEntries[0][1] / validCount) * 100).toFixed(1))
      };

    } else if (activeColumn.type === 'numeric') {
      // Continuous Numeric Histogram & Statistical Distribution
      const nums = rawValues.map(v => Number(v)).filter(n => Number.isFinite(n));
      const min = Math.min(...nums);
      const max = Math.max(...nums);
      const sum = nums.reduce((a, b) => a + b, 0);
      const mean = sum / nums.length;
      
      const sortedNums = [...nums].sort((a, b) => a - b);
      const median = sortedNums.length % 2 === 0
        ? (sortedNums[sortedNums.length / 2 - 1] + sortedNums[sortedNums.length / 2]) / 2
        : sortedNums[Math.floor(sortedNums.length / 2)];

      // 6 to 8 dynamic range buckets
      const binsCount = Math.min(Math.max(Math.ceil(Math.sqrt(nums.length)), 5), 8);
      const range = max - min || 1;
      const binSize = range / binsCount;

      const buckets = Array.from({ length: binsCount }, (_, i) => {
        const bStart = min + i * binSize;
        const bEnd = min + (i + 1) * binSize;
        return {
          name: `${bStart.toFixed(1)} – ${bEnd.toFixed(1)}`,
          count: 0
        };
      });

      nums.forEach(val => {
        let idx = Math.floor((val - min) / binSize);
        if (idx >= binsCount) idx = binsCount - 1;
        buckets[idx].count++;
      });

      items = buckets.map((b, idx) => ({
        name: b.name,
        count: b.count,
        pct: Number(((b.count / nums.length) * 100).toFixed(1)),
        color: COLOR_PALETTE[idx % COLOR_PALETTE.length]
      }));

      stats = {
        type: 'numeric',
        min: Number(min.toFixed(2)),
        max: Number(max.toFixed(2)),
        mean: Number(mean.toFixed(2)),
        median: Number(median.toFixed(2)),
        sum: Number(sum.toFixed(1))
      };

    } else if (activeColumn.type === 'date') {
      // Date Chronological Aggregation
      const dateFreq = {};
      rawValues.forEach(val => {
        const dStr = String(val).slice(0, 10);
        dateFreq[dStr] = (dateFreq[dStr] || 0) + 1;
      });

      const sortedDates = Object.entries(dateFreq).sort((a, b) => a[0].localeCompare(b[0]));
      items = sortedDates.map(([dStr, count], idx) => ({
        name: dStr,
        count,
        pct: Number(((count / validCount) * 100).toFixed(1)),
        color: COLOR_PALETTE[idx % COLOR_PALETTE.length]
      }));

      stats = {
        type: 'date',
        firstDate: sortedDates[0][0],
        lastDate: sortedDates[sortedDates.length - 1][0],
        activeIntervals: sortedDates.length
      };
    }

    return {
      totalRecords: rows.length,
      validRecords: validCount,
      items,
      stats
    };
  }, [rows, activeColumn]);

  // Max value for bar chart sizing
  const maxVal = Math.max(...columnData.items.map(i => i.count), 1);

  // 3. SVG PIE / DONUT CHART GEOMETRY (Pure trigonometry from row frequencies)
  const pieSlices = useMemo(() => {
    let cumulativeAngle = -Math.PI / 2;
    const cx = 100;
    const cy = 100;
    const outerR = 75;
    const innerR = 45;

    const total = columnData.items.reduce((acc, i) => acc + i.count, 0);

    return columnData.items.map(item => {
      const fraction = total > 0 ? item.count / total : 0;
      const sliceAngle = fraction * 2 * Math.PI;

      const startAngle = cumulativeAngle;
      const endAngle = cumulativeAngle + sliceAngle;
      cumulativeAngle += sliceAngle;

      const x1 = cx + outerR * Math.cos(startAngle);
      const y1 = cy + outerR * Math.sin(startAngle);
      const x2 = cx + outerR * Math.cos(endAngle);
      const y2 = cy + outerR * Math.sin(endAngle);

      const x3 = cx + innerR * Math.cos(endAngle);
      const y3 = cy + innerR * Math.sin(endAngle);
      const x4 = cx + innerR * Math.cos(startAngle);
      const y4 = cy + innerR * Math.sin(startAngle);

      const largeArc = sliceAngle > Math.PI ? 1 : 0;

      const pathData = fraction >= 0.999
        ? `M ${cx} ${cy - outerR} A ${outerR} ${outerR} 0 1 1 ${cx} ${cy + outerR} A ${outerR} ${outerR} 0 1 1 ${cx} ${cy - outerR} M ${cx} ${cy - innerR} A ${innerR} ${innerR} 0 1 0 ${cx} ${cy + innerR} A ${innerR} ${innerR} 0 1 0 ${cx} ${cy - innerR} Z`
        : `M ${x1} ${y1} A ${outerR} ${outerR} 0 ${largeArc} 1 ${x2} ${y2} L ${x3} ${y3} A ${innerR} ${innerR} 0 ${largeArc} 0 ${x4} ${y4} Z`;

      return {
        ...item,
        pathData,
        fraction
      };
    });
  }, [columnData]);

  const activeHover = hoveredSlice || pieSlices[0];

  // Render clean empty state if no rows exist
  if (!rows.length) {
    return (
      <div className="bg-white border-2 border-slate-200 rounded-2xl p-8 text-center space-y-3 shadow-xs">
        <AlertCircle className="w-10 h-10 text-slate-400 mx-auto" />
        <h4 className="text-base font-bold text-slate-800 font-display">No Record Data Available</h4>
        <p className="text-xs text-slate-500 max-w-md mx-auto">
          Upload or register a dataset to view dynamic column distributions, frequency histograms, and proportional breakdown charts.
        </p>
      </div>
    );
  }

  return (
    <div className="bg-white border-2 border-slate-300 rounded-2xl p-6 shadow-sm space-y-6">
      {/* Header: Dynamic Column Detection & Type Badge */}
      <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4 pb-5 border-b border-slate-200">
        <div>
          <div className="flex items-center space-x-2 text-xs font-bold uppercase tracking-wider text-blue-600 mb-1">
            <GitMerge className="w-4 h-4 text-blue-600" />
            <span>Automated Dataset Column Visualizer</span>
          </div>
          <h2 className="text-2xl font-black text-slate-900 tracking-tight flex items-center gap-2">
            <span>Bar Chart &amp; Pie Chart for Connected Columns</span>
            <span className="text-xs px-2.5 py-0.5 rounded-full bg-blue-100 text-blue-800 font-bold border border-blue-200 font-mono">
              {rows.length.toLocaleString()} Aligned Records
            </span>
          </h2>
          <p className="text-xs text-slate-500 mt-0.5">
            Columns and data types are automatically parsed from your uploaded files. Click any column below to visualize its distribution.
          </p>
        </div>

        {/* Column Type Stats Badge */}
        <div className="flex items-center space-x-2 bg-slate-100 px-3 py-1.5 rounded-xl border border-slate-200 text-xs font-mono font-medium text-slate-700 shrink-0">
          <Layers className="w-3.5 h-3.5 text-blue-600" />
          <span>{columnTypes.length} Detected Columns</span>
        </div>
      </div>

      {/* Dynamic Column Slicers: 100% Derived from File Keys */}
      <div>
        <span className="text-[11px] font-bold text-slate-500 uppercase tracking-wider block mb-2">
          Select Column to Analyze:
        </span>
        <div className="flex flex-wrap gap-2">
          {columnTypes.map((col) => {
            const isSelected = activeColumn?.id === col.id;
            return (
              <button
                key={col.id}
                onClick={() => {
                  setSelectedColumnId(col.id);
                  setHoveredSlice(null);
                }}
                className={`px-3 py-2 rounded-xl text-xs font-bold transition-all flex items-center space-x-2 border ${
                  isSelected
                    ? 'bg-blue-600 text-white border-blue-600 shadow-sm scale-102'
                    : 'bg-slate-50 hover:bg-slate-100 text-slate-700 border-slate-200'
                }`}
              >
                <span>{getColumnTypeIcon(col.type)}</span>
                <span>{col.label}</span>
                <span className={`text-[10px] px-1.5 py-0.2 rounded-full font-mono font-normal ${
                  isSelected ? 'bg-white/30 text-white' : 'bg-slate-200 text-slate-600'
                }`}>
                  {col.uniqueCount}
                </span>
              </button>
            );
          })}
        </div>
      </div>

      {/* Main Dual Visualization Grid: Dynamic Bar Chart (Left) + Pie Chart (Right) */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* PANEL 1: DYNAMIC BAR CHART */}
        <div className="lg:col-span-7 bg-slate-50 border border-slate-200 rounded-2xl p-5 space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-2">
              <div className="p-1.5 bg-blue-100 text-blue-700 rounded-lg">
                <BarChart3 className="w-4 h-4" />
              </div>
              <div>
                <h4 className="text-sm font-bold text-slate-900 font-display">
                  Bar Chart &bull; {activeColumn?.label || 'Column Distribution'}
                </h4>
                <span className="text-[11px] text-slate-500">
                  {activeColumn?.type === 'numeric' ? 'Continuous Numerical Bin Distribution' : 'Record Frequency Breakdown'}
                </span>
              </div>
            </div>
            <span className="text-[11px] font-mono font-bold text-blue-700 bg-blue-50 px-2.5 py-1 rounded-lg border border-blue-200">
              {columnData.items.length} {activeColumn?.type === 'numeric' ? 'Bins' : 'Categories'}
            </span>
          </div>

          {/* Bar Chart Visual Tracks */}
          <div className="space-y-3 pt-2">
            {columnData.items.map((item, idx) => {
              const barWidth = Math.max(Math.round((item.count / maxVal) * 100), 5);
              const isHovered = hoveredSlice?.name === item.name;

              return (
                <div
                  key={idx}
                  onMouseEnter={() => setHoveredSlice(item)}
                  onMouseLeave={() => setHoveredSlice(null)}
                  className={`p-2.5 rounded-xl transition-all cursor-pointer border ${
                    isHovered
                      ? 'bg-white border-blue-300 shadow-sm ring-2 ring-blue-500/20'
                      : 'bg-white/70 hover:bg-white border-slate-200'
                  }`}
                >
                  <div className="flex items-center justify-between text-xs mb-1.5">
                    <div className="flex items-center space-x-2 truncate">
                      <span className="w-2.5 h-2.5 rounded-full flex-shrink-0" style={{ backgroundColor: item.color }} />
                      <span className="font-bold text-slate-900 truncate" title={item.name}>{item.name}</span>
                    </div>
                    <div className="flex items-center space-x-2 font-mono shrink-0">
                      <span className="font-extrabold text-slate-800">
                        {item.count.toLocaleString()} records
                      </span>
                      <span className="text-xs font-bold text-blue-600 bg-blue-50 px-1.5 py-0.5 rounded border border-blue-200">
                        {item.pct}%
                      </span>
                    </div>
                  </div>

                  {/* Horizontal Bar */}
                  <div className="w-full h-3 bg-slate-100 rounded-full overflow-hidden flex">
                    <div
                      className="h-full rounded-full transition-all duration-500"
                      style={{
                        width: `${barWidth}%`,
                        backgroundColor: item.color
                      }}
                    />
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* PANEL 2: DYNAMIC SVG PIE / DONUT CHART */}
        <div className="lg:col-span-5 bg-slate-50 border border-slate-200 rounded-2xl p-5 space-y-4 flex flex-col justify-between">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-2">
              <div className="p-1.5 bg-orange-100 text-orange-700 rounded-lg">
                <PieIcon className="w-4 h-4" />
              </div>
              <div>
                <h4 className="text-sm font-bold text-slate-900 font-display">
                  Pie Chart &bull; Proportional Share
                </h4>
                <span className="text-[11px] text-slate-500">
                  Relative contribution across {columnData.validRecords.toLocaleString()} observations
                </span>
              </div>
            </div>
            <span className="text-[10px] font-mono font-bold text-orange-700 bg-orange-50 px-2 py-0.5 rounded border border-orange-200">
              100% Normalized
            </span>
          </div>

          {/* SVG Donut Chart */}
          <div className="relative flex items-center justify-center py-2">
            <svg viewBox="0 0 200 200" className="w-48 h-48 drop-shadow-xs">
              {pieSlices.map((slice, idx) => {
                const isHovered = hoveredSlice?.name === slice.name;
                return (
                  <path
                    key={idx}
                    d={slice.pathData}
                    fill={slice.color}
                    opacity={hoveredSlice && !isHovered ? 0.45 : 1}
                    stroke="#ffffff"
                    strokeWidth={isHovered ? '2.5' : '1.5'}
                    className="transition-all duration-200 cursor-pointer hover:scale-102 transform origin-center"
                    onMouseEnter={() => setHoveredSlice(slice)}
                    onMouseLeave={() => setHoveredSlice(null)}
                  />
                );
              })}
            </svg>

            {/* Central Callout Stat */}
            <div className="absolute flex flex-col items-center justify-center text-center pointer-events-none max-w-[90px]">
              <span className="text-[10px] uppercase font-bold text-slate-500 tracking-wider truncate block w-full">
                {activeHover?.name ? activeHover.name : 'Total'}
              </span>
              <span className="text-xl font-black text-slate-900 font-mono tracking-tight">
                {activeHover ? `${activeHover.pct}%` : '100%'}
              </span>
              <span className="text-[10px] font-mono text-slate-400">
                {activeHover ? `${activeHover.count.toLocaleString()} rec` : `${columnData.validRecords} rec`}
              </span>
            </div>
          </div>

          {/* Color-Coded Legend */}
          <div className="space-y-1.5 max-h-48 overflow-y-auto pr-1">
            {columnData.items.map((item, idx) => (
              <div
                key={idx}
                onMouseEnter={() => setHoveredSlice(item)}
                onMouseLeave={() => setHoveredSlice(null)}
                className={`flex items-center justify-between p-1.5 rounded-lg text-xs cursor-pointer transition ${
                  hoveredSlice?.name === item.name
                    ? 'bg-white shadow-xs font-bold text-slate-900'
                    : 'text-slate-600 hover:bg-white/60'
                }`}
              >
                <div className="flex items-center space-x-2 truncate">
                  <span className="w-2.5 h-2.5 rounded-full flex-shrink-0" style={{ backgroundColor: item.color }} />
                  <span className="truncate" title={item.name}>{item.name}</span>
                </div>
                <div className="flex items-center space-x-2 font-mono text-[11px] shrink-0">
                  <span className="text-slate-500">{item.count.toLocaleString()}</span>
                  <span className="font-bold text-slate-800">{item.pct}%</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Dynamic Summary Card (Derived from statistical aggregation) */}
      <div className="bg-gradient-to-r from-blue-50/70 via-slate-50 to-orange-50/70 border border-slate-200 rounded-xl p-4 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 text-xs">
        <div className="flex items-center space-x-2.5">
          <div className="p-2 bg-blue-600 text-white rounded-lg">
            <Layers className="w-4 h-4" />
          </div>
          <div>
            <span className="font-bold text-slate-900 block">
              Column: [{activeColumn?.id}] &bull; Type: {activeColumn?.type.toUpperCase()}
            </span>
            <span className="text-slate-600">
              {columnData.stats?.type === 'numeric'
                ? `Min: ${columnData.stats.min} • Max: ${columnData.stats.max} • Mean: ${columnData.stats.mean} • Sum: ${columnData.stats.sum?.toLocaleString()}`
                : columnData.stats?.type === 'categorical'
                ? `Dominant Value: "${columnData.stats.dominantCategory}" (${columnData.stats.dominantCount} records, ${columnData.stats.dominantPct}%)`
                : `Range: ${columnData.stats?.firstDate} to ${columnData.stats?.lastDate}`}
            </span>
          </div>
        </div>

        <div className="flex items-center space-x-2 font-mono text-[11px] shrink-0">
          <span className="px-2.5 py-1 bg-white border border-slate-200 rounded-lg text-slate-700 font-semibold shadow-2xs">
            Unique Values: {activeColumn?.uniqueCount}
          </span>
          <span className="px-2.5 py-1 bg-blue-600 text-white rounded-lg font-bold shadow-2xs">
            100% Data-Driven
          </span>
        </div>
      </div>
    </div>
  );
}

// Helpers
function formatColumnLabel(str) {
  if (!str) return '';
  return str
    .replace(/_/g, ' ')
    .replace(/([a-z])([A-Z])/g, '$1 $2')
    .replace(/\b\w/g, c => c.toUpperCase());
}

function getColumnTypeIcon(type) {
  switch (type) {
    case 'numeric':
      return '📈';
    case 'date':
      return '📅';
    case 'discrete_numeric':
      return '🔢';
    default:
      return '🏷️';
  }
}
