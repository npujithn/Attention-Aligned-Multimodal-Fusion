/**
 * Automatic Multi-Format Modality Detector & Pipeline Router
 */

export function detectModality(file) {
  const name = file.name.toLowerCase();
  const ext = name.includes('.') ? name.slice(name.lastIndexOf('.')) : '';

  // 1. PDF Documents
  if (ext === '.pdf') {
    return {
      modality: 'pdf',
      label: 'PDF Document Report',
      color: 'orange',
      pipeline: 'PyPDF / Clinical Document NLP',
      extractor: 'Page Extraction & BioClinicalBERT Semantic Vectors',
      icon: 'FileText'
    };
  }

  // 2. Tableau Workbooks
  if (['.twbx', '.twb'].includes(ext)) {
    return {
      modality: 'tableau',
      label: 'Tableau BI Workbook',
      color: 'blue',
      pipeline: 'Tableau XML / Hyper Data Extractor',
      extractor: 'Dimensions, Measures & Calculated Fields',
      icon: 'BarChart3'
    };
  }

  // 3. Images & Maps
  if (['.jpg', '.jpeg', '.png', '.webp', '.tiff', '.bmp'].includes(ext) || name.includes('satellite') || name.includes('map') || name.includes('tile') || (ext === '.xlsx' && name.includes('image'))) {
    return {
      modality: 'image',
      label: 'Spatial Geo-Tiles',
      color: 'orange',
      pipeline: 'Vision Transformer (ViT-B/16)',
      extractor: 'Patch Self-Attention Embeddings (512-d)',
      icon: 'Image'
    };
  }

  // 4. Sensor / Time-Series CSVs
  if (name.includes('sensor') || name.includes('weather') || name.includes('climate') || name.includes('telemetry') || name.includes('temp') || name.includes('humidity')) {
    return {
      modality: 'sensor',
      label: 'Environmental Sensor',
      color: 'blue',
      pipeline: 'Bi-LSTM Temporal Windowing',
      extractor: 'Rolling Moments, Velocity & IQR Anomaly Filter',
      icon: 'Activity'
    };
  }

  // 5. Text / Clinical & Google Trends (.txt, .docx, .md)
  if (['.txt', '.docx', '.md'].includes(ext) || name.includes('text') || name.includes('trend') || name.includes('query') || name.includes('symptom') || name.includes('report')) {
    return {
      modality: 'text',
      label: 'Syndromic Text Signals',
      color: 'blue',
      pipeline: 'BioClinicalBERT Tokenizer',
      extractor: 'Contextual Semantic Embeddings (768-d)',
      icon: 'FileText'
    };
  }

  // 6. Tabular / Structured CSV & Excel
  if (['.csv', '.xlsx', '.xls', '.parquet', '.json'].includes(ext)) {
    return {
      modality: 'tabular',
      label: 'Clinical Tabular Dataset',
      color: 'orange',
      pipeline: 'TabNet / Robust Scaling',
      extractor: 'Dense Feature Projection & Target Encoding',
      icon: 'Table'
    };
  }

  // Fallback
  return {
    modality: 'tabular',
    label: 'Generic Data',
    color: 'blue',
    pipeline: 'AutoML Ingestion Pipeline',
    extractor: 'Dense Representation',
    icon: 'File'
  };
}

export function formatBytes(bytes, decimals = 1) {
  if (bytes === 0) return '0 B';
  const k = 1024;
  const dm = decimals < 0 ? 0 : decimals;
  const sizes = ['B', 'KB', 'MB', 'GB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return parseFloat((bytes / Math.pow(k, i)).toFixed(dm)) + ' ' + sizes[i];
}
