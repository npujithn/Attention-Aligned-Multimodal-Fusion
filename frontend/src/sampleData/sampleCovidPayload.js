/**
 * Canonical Multimodal Signal Payload:
 * Text, Image, Sensor, and Tabular Signals
 */

export const SAMPLE_COVID_FILES = [
  {
    id: 'sample-text-signal',
    name: 'TEXT-DATA.csv',
    size: 16064,
    type: 'text/csv',
    modality: 'text',
    label: 'Text Signals (Syndromic NLP Queries)',
    pipeline: 'BioClinicalBERT Tokenizer & Search Intensity',
    summary: 'Syndromic query volume and respiratory symptom search trends indexed across states.'
  },
  {
    id: 'sample-image-signal',
    name: 'IMAGE-DATA.csv',
    size: 4217,
    type: 'text/csv',
    modality: 'image',
    label: 'Image Signals (Spatial Geo-Tiles)',
    pipeline: 'Vision Transformer (ViT-B/16) Density Projection',
    summary: 'Satellite & OpenStreetMap urban density tiles and spatial morphology metrics.'
  },
  {
    id: 'sample-sensor-signal',
    name: 'SENSOR-DATA.csv',
    size: 11289,
    type: 'text/csv',
    modality: 'sensor',
    label: 'Sensor Signals (Microclimate Telemetry)',
    pipeline: 'Bi-LSTM Temporal Windowing',
    summary: 'Ambient microclimate environmental sensors: Temperature (°C), Relative Humidity (%), and Precipitation (mm).'
  },
  {
    id: 'sample-tabular-signal',
    name: 'TABULAR-DATA.csv',
    size: 22897,
    type: 'text/csv',
    modality: 'tabular',
    label: 'Tabular Signals (Clinical & Epidemiological Records)',
    pipeline: 'TabNet Feature Attention & Gated Late Fusion',
    summary: 'State-level clinical registries: active infections, daily incidence, discharges, and mortality.'
  }
];

export const SYNCHRONIZED_TIMESERIES = [
  { date: '2024-01-01', temp: 66.8, vibration: 2.14, humidity: 52.1, activeCases: 84, output: 84, anomaly: false },
  { date: '2024-01-02', temp: 67.3, vibration: 2.20, humidity: 51.8, activeCases: 86, output: 86, anomaly: false },
  { date: '2024-01-03', temp: 68.1, vibration: 2.25, humidity: 50.9, activeCases: 88, output: 88, anomaly: false },
  { date: '2024-01-04', temp: 72.4, vibration: 3.45, humidity: 53.4, activeCases: 91, output: 91, anomaly: true },
  { date: '2024-01-05', temp: 69.0, vibration: 2.31, humidity: 51.5, activeCases: 85, output: 85, anomaly: false },
  { date: '2024-01-06', temp: 74.2, vibration: 4.10, humidity: 54.2, activeCases: 92, output: 92, anomaly: true },
  { date: '2024-01-07', temp: 68.5, vibration: 2.28, humidity: 51.2, activeCases: 87, output: 87, anomaly: false }
];

