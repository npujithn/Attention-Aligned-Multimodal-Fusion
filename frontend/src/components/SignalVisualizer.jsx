import React, { useState } from 'react';
import { LineChart, Calendar, AlertOctagon, TrendingUp } from 'lucide-react';
import { SYNCHRONIZED_TIMESERIES } from '../sampleData/sampleCovidPayload';

export default function SignalVisualizer({ timeseries }) {
  const [selectedMetric, setSelectedMetric] = useState('cases_humidity');

  const streamData = Array.isArray(timeseries) && timeseries.length > 0
    ? timeseries
    : SYNCHRONIZED_TIMESERIES;

  const maxCases = Math.max(...streamData.map(d => Number(d.activeCases) || 0), 100);
  const maxHumidity = 100;

  return (
    <div className="bg-white border-2 border-slate-300 rounded-2xl p-6 shadow-xs font-sans">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-5">
        <div>
          <h3 className="text-sm font-bold text-slate-900 flex items-center gap-2">
            <LineChart className="w-4 h-4 text-emerald-600" />
            <span>Temporally Aligned Cross-Signal Streams</span>
          </h3>
          <p className="text-xs text-slate-500 mt-0.5">
            Synchronized daily telemetry: Sensor Microclimate vs Epidemiological Curve vs Query Surge
          </p>
        </div>

        {/* Metric Selector Tabs */}
        <div className="flex items-center bg-slate-100 p-1 rounded-xl border border-slate-200 text-xs font-medium">
          <button
            onClick={() => setSelectedMetric('cases_humidity')}
            className={`px-3 py-1 rounded-lg transition-colors ${
              selectedMetric === 'cases_humidity' ? 'bg-white text-blue-700 shadow-xs font-bold' : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            Cases vs Humidity
          </button>
          <button
            onClick={() => setSelectedMetric('search_temp')}
            className={`px-3 py-1 rounded-lg transition-colors ${
              selectedMetric === 'search_temp' ? 'bg-white text-blue-700 shadow-xs font-bold' : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            Search vs Temp
          </button>
        </div>
      </div>

      {/* SVG Responsive Multi-Axis Chart */}
      <div className="bg-slate-50/80 rounded-xl p-4 border border-slate-200">
        <div className="h-56 w-full relative flex items-end justify-between gap-3 pt-6 pb-4 px-2">
          {streamData.map((d, i) => {
            const activeCases = Number(d.activeCases) || 0;
            const humidity = Number(d.humidity) || 0;
            const searchInterest = Number(d.searchInterest) || 0;
            const temp = Number(d.temp) || 0;

            const caseHeight = Math.min(100, Math.max(5, (activeCases / maxCases) * 100));
            const humHeight = Math.min(100, Math.max(5, (humidity / maxHumidity) * 100));
            const searchHeight = Math.min(100, Math.max(5, (searchInterest / 100) * 100));
            const tempHeight = Math.min(100, Math.max(5, (temp / 40) * 100));

            const dateStr = d.date ? String(d.date) : `T-${i+1}`;

            return (
              <div key={i} className="flex-1 flex flex-col items-center h-full justify-end group relative">
                {/* Tooltip on Hover */}
                <div className="absolute -top-12 z-20 hidden group-hover:flex flex-col items-center bg-white border border-slate-300 text-slate-800 text-[11px] px-2.5 py-1.5 rounded-lg shadow-xl pointer-events-none whitespace-nowrap">
                  <span className="font-bold text-blue-700">{dateStr}</span>
                  <span>Active Cases: <strong>{activeCases}</strong></span>
                  <span>Humidity: <strong>{humidity}%</strong> | Temp: <strong>{temp}°C</strong></span>
                  <span>Search Interest: <strong>{searchInterest}</strong></span>
                </div>

                {/* Anomaly Badge */}
                {d.anomaly && (
                  <span className="absolute -top-3 text-[10px] text-rose-600 font-bold flex items-center">
                    • Alert
                  </span>
                )}

                {/* Dual Column Bars */}
                <div className="w-full max-w-[28px] flex items-end justify-center gap-1 h-full">
                  {/* Primary Signal Bar */}
                  <div
                    style={{ height: `${selectedMetric === 'cases_humidity' ? caseHeight : searchHeight}%` }}
                    className={`w-1/2 rounded-t-sm transition-all duration-300 ${
                      selectedMetric === 'cases_humidity'
                        ? 'bg-purple-500 hover:bg-purple-600'
                        : 'bg-blue-500 hover:bg-blue-600'
                    }`}
                  />
                  {/* Secondary Telemetry Bar */}
                  <div
                    style={{ height: `${selectedMetric === 'cases_humidity' ? humHeight : tempHeight}%` }}
                    className={`w-1/2 rounded-t-sm transition-all duration-300 ${
                      selectedMetric === 'cases_humidity'
                        ? 'bg-emerald-500 hover:bg-emerald-600'
                        : 'bg-amber-500 hover:bg-amber-600'
                    }`}
                  />
                </div>

                <span className="text-[10px] text-slate-500 mt-2 font-mono truncate w-full text-center">
                  {dateStr.length > 5 ? dateStr.slice(5) : dateStr}
                </span>
              </div>
            );
          })}
        </div>

        {/* Legend */}
        <div className="flex flex-wrap items-center justify-center gap-6 pt-3 border-t border-slate-200 text-xs text-slate-600">
          <div className="flex items-center space-x-1.5">
            <span className="w-2.5 h-2.5 rounded-sm bg-purple-500"></span>
            <span>Tabular Active Cases (Epidemic Load)</span>
          </div>
          <div className="flex items-center space-x-1.5">
            <span className="w-2.5 h-2.5 rounded-sm bg-emerald-500"></span>
            <span>Sensor Relative Humidity (%)</span>
          </div>
          <div className="flex items-center space-x-1.5">
            <span className="w-2.5 h-2.5 rounded-sm bg-rose-500"></span>
            <span>Spatiotemporal Anomaly Threshold</span>
          </div>
        </div>
      </div>
    </div>
  );
}
