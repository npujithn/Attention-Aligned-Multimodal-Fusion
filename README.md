# Attention-Aligned Multimodal Fusion for Edge Intelligence

A multimodal analytics platform designed to ingest and analyze four types of signals—**text, image, sensor, and tabular data**—using modality-specific processing, attention-based alignment, and gated feature fusion. The project includes a React frontend and a Python FastAPI backend.

## Project Overview

The platform provides a workflow for uploading heterogeneous datasets, inspecting their structure and quality, running multimodal analysis, and exploring results through an interactive dashboard.

### Core capabilities

- **Multimodal ingestion:** accepts text, image, sensor, and tabular datasets.
- **Data inspection and preparation:** detects file characteristics, evaluates data quality, and prepares data for analysis.
- **Attention-based alignment:** uses PyTorch components for cross-modal attention over modality representations.
- **Gated late fusion:** combines aligned modality features using learned modality weights.
- **Analytics dashboard:** visualizes signals, modality weights, data quality, and analysis results.
- **Federated/edge research components:** includes orchestration, secure aggregation, robust aggregation, benchmarking, and MLOps-related modules.
- **AI-assisted analysis:** optionally connects to OpenRouter using an API key supplied through an environment variable.

## Technology Stack

| Area | Technologies |
|---|---|
| Frontend | React, Vite, JavaScript, Tailwind CSS |
| Backend | Python, FastAPI, Uvicorn |
| Machine learning | PyTorch, Transformers, scikit-learn, XGBoost |
| Data processing | Pandas, NumPy, SciPy, OpenPyXL |
| Visualization | Plotly, SHAP |
| Optional AI integration | OpenRouter API |
| Deployment support | Docker, Docker Compose |

## Repository Structure

```text
.
├── frontend/
│   ├── src/
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── src/
│   ├── federated/
│   ├── cross_modal_network.py
│   ├── dynamic_analyzer.py
│   ├── openrouter_analyzer.py
│   └── pipeline_processor.py
├── dataset/             # Sample datasets used by the application
├── data/nodes/          # Sample regional node data
├── tests/
├── server.py            # FastAPI application
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── .env.example
```

Local user databases, uploaded files, environment secrets, dependency folders, and generated frontend build files are excluded from version control.

## Getting Started (Windows)

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-GITHUB-USERNAME/Attention-Aligned-Multimodal-Fusion.git
cd Attention-Aligned-Multimodal-Fusion
```

### 2. Create and activate a Python virtual environment

```bash
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install Python dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

> PyTorch installation can vary by operating system and hardware. If the default installation does not work, use the official PyTorch installation selector to choose the appropriate CPU or CUDA command.

### 4. Configure environment variables (optional AI integration)

```bash
copy .env.example .env
```

Open `.env` and replace `your_openrouter_api_key_here` with your own OpenRouter API key. Keep `.env` private; it is excluded by `.gitignore`. The application can be explored without configuring an API key, but features that call the external AI service require one.

### 5. Install frontend dependencies and build

```bash
cd frontend
npm install
npm run build
cd ..
```

### 6. Start the application

```bash
python server.py
```

Open **http://localhost:8000** in your browser. The backend health endpoint is available at **http://localhost:8000/api/health**.

### Frontend development mode

For frontend-only development, open a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Vite starts the development server at the address printed in the terminal (configured for port 3000).

## Docker

Build and start the application with Docker Compose:

```bash
docker compose up --build
```

Then open **http://localhost:8000**.

## API

The FastAPI application exposes endpoints for health checks, sample files, file uploads, analysis, and other multimodal/federated workflows. Once the backend is running, interactive API documentation is available at:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Security Notes

- Never commit `.env`, API keys, database files, personal user data, or private uploads.
- Create your own `.env` from `.env.example`.
- Rotate any API key that has previously been exposed in source files or shared archives.
- Change or remove demo credentials before deploying the application for real users.
- Configure CORS, authentication, storage, and secrets appropriately before public production deployment.

## Research and Demonstration Notes

This repository contains implementation modules and demonstration configurations for attention-based multimodal fusion and federated/edge workflows. Hardware profiles, latency values, privacy budgets, and benchmark figures shown in the demo should be treated as configured or simulated values unless independently reproduced on the target hardware and validated with documented experiments.

## License

No license has been specified yet. Add a license file if you intend to permit reuse or redistribution.
