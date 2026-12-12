import React, { useState, useEffect } from 'react';
import Navbar from './components/Navbar';
import FileUploader from './components/FileUploader';
import PipelineRunner from './components/PipelineRunner';
import ConnectedColumnsVisualizer from './components/ConnectedColumnsVisualizer';
import PowerBICombinedDashboard from './components/PowerBICombinedDashboard';
import ConnectedInformationGraph from './components/ConnectedInformationGraph';
import GraphicalDataAnalyzer from './components/GraphicalDataAnalyzer';
import FileContentInspector from './components/FileContentInspector';
import AiAnalyticsConsole from './components/AiAnalyticsConsole';
import ErrorBoundary from './components/ErrorBoundary';
import DecentralizedExplorer from './components/DecentralizedExplorer';
import { SAMPLE_COVID_FILES } from './sampleData/sampleCovidPayload';
import { analyzeMultimodalData } from './utils/multimodalAnalyzer';
import { Terminal, Sparkles, BarChart3, Layers, Database, Lock, ArrowRight } from 'lucide-react';

export default function App() {
  // Public Explorer state
  const [files, setFiles] = useState([]);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [currentStage, setCurrentStage] = useState(0);
  const [analysisResult, setAnalysisResult] = useState(null);
  const [showJsonTerminal, setShowJsonTerminal] = useState(false);

  // Public Explorer actions
  const handleLoadSample = async () => {
    try {
      const res = await fetch('/api/sample-files');
      if (res.ok) {
        const data = await res.json();
        const formatted = data.files.map((f) => ({
          ...f,
          color: f.modality === 'sensor' || f.modality === 'text' || f.modality === 'tableau' ? 'blue' : 'orange'
        }));
        setFiles(formatted);
        setAnalysisResult(null);
        setCurrentStage(0);
        return;
      }
    } catch (e) {}

    const formatted = SAMPLE_COVID_FILES.map((f) => ({
      ...f,
      color: f.modality === 'sensor' || f.modality === 'text' || f.modality === 'tableau' ? 'blue' : 'orange'
    }));
    setFiles(formatted);
    setAnalysisResult(null);
    setCurrentStage(0);
  };

  const handleReset = () => {
    setFiles([]);
    setAnalysisResult(null);
    setCurrentStage(0);
    setIsAnalyzing(false);
  };

  const runAnalysis = async () => {
    if (files.length === 0) return;
    setIsAnalyzing(true);
    setCurrentStage(1);
    setAnalysisResult(null);

    const hasBinaryFiles = files.some((f) => f.fileObject);
    let apiPromise;

    if (hasBinaryFiles) {
      const formData = new FormData();
      files.forEach((f) => {
        if (f.fileObject) {
          formData.append('files', f.fileObject);
        }
      });
      apiPromise = fetch('/api/upload-and-analyze', {
        method: 'POST',
        body: formData
      })
        .then((r) => (r.ok ? r.json() : null))
        .catch(() => null);
    } else {
      apiPromise = fetch('/api/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ file_names: files.map((f) => f.name) })
      })
        .then((r) => (r.ok ? r.json() : null))
        .catch(() => null);
    }

    const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
    for (let s = 2; s <= 7; s++) {
      await sleep(340);
      setCurrentStage(s);
    }

    let apiData = null;
    try {
      apiData = await apiPromise;
    } catch (e) {}

    await sleep(200);

    const fallback = analyzeMultimodalData(files);
    const finalResult = apiData || fallback;

    if (!finalResult.metrics) finalResult.metrics = fallback.metrics;
    if (!finalResult.qualityReport) finalResult.qualityReport = fallback.qualityReport;
    if (!finalResult.modalityContributions) finalResult.modalityContributions = fallback.modalityContributions;
    if (!finalResult.attentionMatrix) finalResult.attentionMatrix = fallback.attentionMatrix;

    setAnalysisResult(finalResult);
    setIsAnalyzing(false);
  };

  return (
    <div className="min-h-screen bg-slate-100 text-slate-900 flex flex-col font-sans">
      <Navbar
        onReset={handleReset}
        onLoadSample={handleLoadSample}
        isAnalyzing={isAnalyzing}
      />

      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 py-8 space-y-8">
        <section className="text-center max-w-4xl mx-auto space-y-3 pt-2">
              <div className="inline-flex items-center space-x-2 px-3.5 py-1 rounded-full bg-blue-50 border border-blue-200 text-blue-800 text-xs font-heading font-semibold shadow-2xs">
                <Sparkles className="w-3.5 h-3.5 text-orange-500" />
                <span>Attention-Aligned Multimodal Edge Intelligence</span>
              </div>
              <h2 className="text-3xl sm:text-4xl lg:text-5xl font-heading font-bold text-slate-900 tracking-tight leading-tight">
                Edge Intelligence Multimodal Signal Alignment & Decision Engine
              </h2>
              <p className="text-sm sm:text-base text-slate-600 leading-relaxed font-sans font-normal">
                Ingest and align heterogeneous edge signal streams: <strong>Text Signals</strong> (NLP Query Trends), <strong>Image Signals</strong> (Spatial Geo-Tiles), <strong>Sensor Signals</strong> (Environmental Telemetry), and <strong>Tabular Signals</strong> (Clinical & Epidemiological Records).
              </p>
            </section>

            {/* File Ingestion Portal */}
            <FileUploader
              files={files}
              setFiles={setFiles}
              onAnalyze={runAnalysis}
              isAnalyzing={isAnalyzing}
              onLoadSample={handleLoadSample}
            />

            {/* Pipeline Runner */}
            <PipelineRunner
              currentStage={currentStage}
              isAnalyzing={isAnalyzing}
            />

            {/* Analytics Dashboard */}
            {analysisResult && (
              <ErrorBoundary onReset={handleReset}>
                <section className="space-y-8 pt-4">
                  <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b-2 border-slate-200 pb-4">
                    <div>
                      <h3 className="text-xl sm:text-2xl font-heading font-bold text-slate-900 flex items-center gap-2">
                        <span>Attention-Aligned Multimodal Edge Decision Dashboard</span>
                        <span className="text-xs px-2.5 py-0.5 rounded-full bg-blue-100 text-blue-800 border border-blue-200 font-heading font-bold font-mono">
                          Edge Multimodal Attention Active
                        </span>
                      </h3>
                      <p className="text-xs sm:text-sm text-slate-500 mt-0.5 font-sans">
                        Multi-head cross-attention alignment and learnable gated late fusion across Text, Image, Sensor, and Tabular signals for Edge Intelligence.
                      </p>
                    </div>

                    <button
                      onClick={() => setShowJsonTerminal(!showJsonTerminal)}
                      className="flex items-center space-x-1.5 px-3.5 py-1.5 bg-white hover:bg-slate-50 border border-slate-300 text-slate-700 text-xs rounded-lg font-mono font-semibold transition-colors shadow-2xs self-start sm:self-auto"
                    >
                      <Terminal className="w-3.5 h-3.5 text-blue-600" />
                      <span>{showJsonTerminal ? 'Hide Raw JSON' : 'View Inference JSON'}</span>
                    </button>
                  </div>

                  {showJsonTerminal && (
                    <div className="bg-slate-50 text-slate-800 rounded-2xl border border-slate-300 p-4 font-mono text-xs overflow-x-auto max-h-80 shadow-xs">
                      <pre>{JSON.stringify(analysisResult, null, 2)}</pre>
                    </div>
                  )}

                  <AiAnalyticsConsole analysisResult={analysisResult} />
                  <ConnectedColumnsVisualizer analysis={analysisResult} />
                  <GraphicalDataAnalyzer analysis={analysisResult} />
                  <ConnectedInformationGraph connectedInfo={analysisResult.connectedInformation} />
                  <FileContentInspector manifest={analysisResult.uploadedManifest} />

                  <div className="pt-2">
                    <div className="flex items-center space-x-2 text-xs font-bold uppercase tracking-wider text-orange-600 mb-3">
                      <BarChart3 className="w-4 h-4" />
                      <span>Executive Combined Visual Analytics</span>
                    </div>
                    <PowerBICombinedDashboard analysis={analysisResult} />
                  </div>

                  {/* EDGE INTELLIGENCE EXPLORER EXCLUSIVELY ON UPLOADED DATASET AT THE END */}
                  <div className="pt-4 border-t-2 border-slate-300/80">
                    <DecentralizedExplorer analysisResult={analysisResult} files={files} />
                  </div>
                </section>
              </ErrorBoundary>
            )}
      </main>

      {/* Footer */}
      <footer className="border-t border-slate-200 py-6 px-6 mt-12 bg-white text-xs text-slate-500 shadow-2xs">
        <div className="max-w-7xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-4">
          <div>
            <span className="text-slate-900 font-extrabold">Attention-Aligned Multimodal Fusion for Edge Intelligence</span> &bull; 2026 Production Edition
          </div>
          <div className="flex items-center space-x-3 text-slate-600 font-medium">
            <span className="text-blue-700 font-bold">Text (NLP Queries)</span>
            <span>&bull;</span>
            <span className="text-indigo-700 font-bold">Image (ViT Geo-Tiles)</span>
            <span>&bull;</span>
            <span className="text-emerald-700 font-bold">Sensor (Microclimate Telemetry)</span>
            <span>&bull;</span>
            <span className="text-purple-700 font-bold">Tabular (Clinical Records)</span>
            <span>&bull;</span>
            <span className="text-orange-700 font-black">Edge Intelligence DP-SGD</span>
          </div>
        </div>
      </footer>
    </div>
  );
}
