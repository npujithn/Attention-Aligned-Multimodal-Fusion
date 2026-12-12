"""
Production FastAPI Backend Server for Cross-Modal Attention Analytics Platform
Serves:
  - REST API (/api/health, /api/sample-files, /api/upload, /api/analyze, /api/upload-and-analyze, /api/timeseries)
  - React Single Page Application (frontend/dist) on port 8000
"""

import os
import shutil
from datetime import datetime, timezone
from typing import List, Optional
from fastapi import FastAPI, File, UploadFile, HTTPException, Header, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

# Import dynamic and pipeline analysis engines
from src.dynamic_analyzer import analyze_any_uploaded_datasets, inspect_file
from src.user_db_manager import user_db_manager

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_DIR = os.path.join(BASE_DIR, "dataset")
FRONTEND_DIST = os.path.join(BASE_DIR, "frontend", "dist")
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")

os.makedirs(UPLOAD_DIR, exist_ok=True)

app = FastAPI(
    title="Attention-Aligned Multimodal Fusion for Edge Intelligence API",
    version="3.0.0",
    description="Edge Intelligence Multimodal Ingestion: Integrating Text, Image, Sensor, and Tabular Signals with On-Device Cross-Modal Attention Alignment, Quantized Execution & Differential Privacy"
)

# Enable CORS for local testing & separate dev ports
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health_check():
    return {
        "status": "online",
        "system": "Attention-Aligned Multimodal Fusion for Edge Intelligence",
        "modalities": ["text", "image", "sensor", "tabular"],
        "version": "3.0.0-prod",
        "backend": "FastAPI / PyTorch",
        "port": 8000
    }


@app.get("/api/sample-files")
def get_sample_files():
    """
    Returns the canonical 4 multimodal signals: Text, Image, Sensor, and Tabular.
    Copies sample datasets to upload directory if not already present.
    """
    exam1_dir = os.path.join(DATASET_DIR, "exam_1")
    canonical_files = [
        {
            "id": "sample-text-signal",
            "name": "TEXT-DATA.csv",
            "modality": "text",
            "label": "Text Signals (Syndromic NLP Queries)",
            "pipeline": "BioClinicalBERT Tokenizer & Search Intensity",
            "summary": "Syndromic query volume and respiratory symptom search trends indexed across states."
        },
        {
            "id": "sample-image-signal",
            "name": "IMAGE-DATA.csv",
            "modality": "image",
            "label": "Image Signals (Spatial Geo-Tiles)",
            "pipeline": "Vision Transformer (ViT-B/16) Density Projection",
            "summary": "Satellite & OpenStreetMap urban density tiles and spatial morphology metrics."
        },
        {
            "id": "sample-sensor-signal",
            "name": "SENSOR-DATA.csv",
            "modality": "sensor",
            "label": "Sensor Signals (Microclimate Telemetry)",
            "pipeline": "Bi-LSTM Temporal Windowing",
            "summary": "Ambient microclimate environmental sensors: Temperature (°C), Relative Humidity (%), and Precipitation (mm)."
        },
        {
            "id": "sample-tabular-signal",
            "name": "TABULAR-DATA.csv",
            "modality": "tabular",
            "label": "Tabular Signals (Clinical & Epidemiological Records)",
            "pipeline": "TabNet Feature Attention & Gated Late Fusion",
            "summary": "State-level clinical registries: active infections, daily incidence, discharges, and mortality."
        }
    ]

    result = []
    for item in canonical_files:
        src_path = os.path.join(exam1_dir, item["name"])
        target_path = os.path.join(UPLOAD_DIR, item["name"])
        if os.path.exists(src_path):
            shutil.copy2(src_path, target_path)
            size = os.path.getsize(target_path)
        elif os.path.exists(target_path):
            size = os.path.getsize(target_path)
        else:
            size = 15000
        item_copy = dict(item)
        item_copy["size"] = size
        result.append(item_copy)

    return {"files": result}


@app.post("/api/upload")
async def upload_files(files: List[UploadFile] = File(...)):
    """
    Accepts uploaded heterogeneous files, saves them to uploads/ directory,
    and returns detected modality and assigned pipeline.
    """
    uploaded_manifest = []
    for file in files:
        target_path = os.path.join(UPLOAD_DIR, file.filename)
        with open(target_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        size = os.path.getsize(target_path)
        info = inspect_file(target_path, file.filename)

        uploaded_manifest.append({
            "id": f"up_{file.filename}",
            "name": file.filename,
            "size": size,
            "modality": info["modality"],
            "label": info["label"],
            "pipeline": info["pipeline"],
            "rows": info["rows_count"],
            "quality": info["quality_score"],
            "path": target_path
        })

    return {"uploaded_files": uploaded_manifest, "count": len(uploaded_manifest)}


@app.post("/api/upload-and-analyze")
async def upload_and_analyze(files: List[UploadFile] = File(...)):
    """
    Accepts ANY separate uploaded files, saves them, inspects their modality,
    and returns real-time multimodal fusion and cross-attention analysis
    specifically customized to the files uploaded.
    """
    if not files:
        raise HTTPException(status_code=400, detail="No files uploaded")

    saved_file_records = []
    for file in files:
        target_path = os.path.join(UPLOAD_DIR, file.filename)
        with open(target_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        saved_file_records.append({
            "filepath": target_path,
            "filename": file.filename
        })

    analysis = analyze_any_uploaded_datasets(saved_file_records)
    return analysis


class AnalyzeRequest(BaseModel):
    file_names: Optional[List[str]] = []


@app.post("/api/analyze")
def analyze_multimodal(req: AnalyzeRequest):
    """
    Executes real-time end-to-end multimodal pipeline for the requested files.
    Looks for files in uploads/ or dataset/ directory.
    """
    try:
        file_records = []
        if req.file_names:
            for fname in req.file_names:
                # Check in uploads first, then dataset
                p_upload = os.path.join(UPLOAD_DIR, fname)
                p_dataset = os.path.join(DATASET_DIR, fname)
                if os.path.exists(p_upload):
                    file_records.append({"filepath": p_upload, "filename": fname})
                elif os.path.exists(p_dataset):
                    file_records.append({"filepath": p_dataset, "filename": fname})
                else:
                    # Synthetic/sample fallback
                    file_records.append({"filepath": p_dataset, "filename": fname})
        if not file_records:
            raise HTTPException(status_code=400, detail="No dataset files provided for analysis. Please upload or register data files.")

        analysis = analyze_any_uploaded_datasets(file_records)
        return analysis

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


SYNCHRONIZED_TIMESERIES = [
    {"date": "2024-01-01", "temp": 17.9, "humidity": 75.7, "activeCases": 213, "searchInterest": 32, "anomaly": False},
    {"date": "2024-01-02", "temp": 18.4, "humidity": 76.2, "activeCases": 228, "searchInterest": 34, "anomaly": False},
    {"date": "2024-01-03", "temp": 19.1, "humidity": 77.8, "activeCases": 245, "searchInterest": 38, "anomaly": False},
    {"date": "2024-01-04", "temp": 18.7, "humidity": 81.0, "activeCases": 290, "searchInterest": 45, "anomaly": True},
    {"date": "2024-01-05", "temp": 20.2, "humidity": 82.5, "activeCases": 360, "searchInterest": 54, "anomaly": True},
    {"date": "2024-01-06", "temp": 21.0, "humidity": 84.1, "activeCases": 440, "searchInterest": 62, "anomaly": True},
    {"date": "2024-01-07", "temp": 22.3, "humidity": 86.4, "activeCases": 590, "searchInterest": 78, "anomaly": True}
]

@app.get("/api/timeseries")
def get_timeseries():
    return {"timeseries": SYNCHRONIZED_TIMESERIES}


class AskAIRequest(BaseModel):
    query: str
    context: Optional[dict] = {}


class ConfigureAIRequest(BaseModel):
    api_key: Optional[str] = None
    model: Optional[str] = None


@app.get("/api/ai/status")
def get_ai_status():
    """
    Returns OpenRouter connection status, tier, and active model.
    """
    from src.openrouter_analyzer import check_openrouter_status
    return check_openrouter_status()


@app.post("/api/ai/ask")
def ask_ai(req: AskAIRequest):
    """
    Interactively queries OpenRouter LLM regarding the uploaded datasets.
    """
    from src.openrouter_analyzer import ask_openrouter_about_data
    return ask_openrouter_about_data(req.query, req.context or {})


@app.post("/api/ai/configure")
def configure_ai(req: ConfigureAIRequest):
    """
    Updates the OpenRouter API key or active model at runtime.
    """
    import os
    if req.api_key:
        os.environ["OPENROUTER_API_KEY"] = req.api_key
    if req.model:
        os.environ["OPENROUTER_MODEL"] = req.model
    from src.openrouter_analyzer import check_openrouter_status
    return check_openrouter_status()


# =====================================================================
# MULTI-TENANT USER AUTHENTICATION & ISOLATED DATABASE API
# =====================================================================

class RegisterRequest(BaseModel):
    email: str
    password: str
    fullName: str
    organization: Optional[str] = "Health Analytics Lab"
    role: Optional[str] = "Epidemiological Analyst"


class LoginRequest(BaseModel):
    email: str
    password: str


class LiveTelemetryRequest(BaseModel):
    state: Optional[str] = "Maharashtra"
    temperature: Optional[float] = 23.5
    humidity: Optional[float] = 86.2
    active_cases: Optional[int] = 520
    search_interest: Optional[int] = 84


def get_current_user_or_401(authorization: Optional[str] = Header(None)) -> dict:
    """Authenticates request using Bearer token from Authorization header."""
    if not authorization:
        raise HTTPException(status_code=401, detail="Authentication required. Please sign in.")
    token = authorization.replace("Bearer ", "").strip()
    user = user_db_manager.get_user_by_token(token)
    if not user:
        raise HTTPException(status_code=401, detail="Session expired or invalid token. Please sign in again.")
    return user


@app.post("/api/auth/register")
def register_account(req: RegisterRequest):
    """
    Registers a new user and automatically provisions a dedicated,
    isolated SQLite database (data/users/{userId}/user.db) and private upload folder.
    """
    try:
        user_info = user_db_manager.register_user(
            email=req.email,
            password=req.password,
            full_name=req.fullName,
            organization=req.organization or "Health Analytics Lab",
            role=req.role or "Epidemiological Analyst"
        )
        stats = user_db_manager.get_user_db_stats(user_info["userId"])
        user_info["dbStats"] = stats
        return user_info
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Registration failed: {str(e)}")


@app.post("/api/auth/login")
def login_account(req: LoginRequest):
    """
    Authenticates user with email and password, establishing an isolated session.
    """
    try:
        user_info = user_db_manager.authenticate_user(req.email, req.password)
        stats = user_db_manager.get_user_db_stats(user_info["userId"])
        user_info["dbStats"] = stats
        return user_info
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Authentication failed: {str(e)}")


@app.get("/api/auth/me")
def get_current_profile(authorization: Optional[str] = Header(None)):
    """
    Returns the currently logged-in user profile, session details, and isolated DB status.
    """
    user = get_current_user_or_401(authorization)
    stats = user_db_manager.get_user_db_stats(user["userId"])
    user["dbStats"] = stats
    return user


@app.post("/api/auth/logout")
def logout_account(authorization: Optional[str] = Header(None)):
    """
    Terminates the active session token.
    """
    if authorization:
        token = authorization.replace("Bearer ", "").strip()
        user_db_manager.invalidate_token(token)
    return {"message": "Session terminated successfully"}


@app.post("/api/user/upload-and-auto-analyze")
async def user_upload_and_auto_analyze(
    files: List[UploadFile] = File(...),
    authorization: Optional[str] = Header(None)
):
    """
    PRIMARY LIVE UPLOAD PORTAL ENDPOINT:
    1. Authenticates the user session.
    2. Stores uploaded files into the user's private storage (data/users/{userId}/uploads/).
    3. Catalogs file metadata directly into user's isolated SQLite DB (files table).
    4. Automatically runs the Multimodal Fusion Analysis pipeline on the new + existing files.
    5. Saves the complete analysis snapshot into user's isolated SQLite DB (analyses table).
    6. Returns real-time updated analysis & dashboard payload immediately.
    """
    user = get_current_user_or_401(authorization)
    user_id = user["userId"]
    user_upload_dir = user_db_manager.get_user_upload_dir(user_id)

    try:
        # 1. Save uploaded files to private user directory & record in user DB
        saved_files = []
        for file in files:
            target_path = os.path.join(user_upload_dir, file.filename)
            with open(target_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)

            # Inspect file metadata
            meta = inspect_file(target_path, file.filename)
            file_record = {
                "filename": file.filename,
                "original_name": file.filename,
                "modality": meta.get("modality", "tabular"),
                "label": meta.get("label", "Dataset"),
                "size": os.path.getsize(target_path),
                "rows": meta.get("rows_count", 0),
                "columns": meta.get("columns", []),
                "quality": meta.get("quality_score", 99.0)
            }
            user_db_manager.save_user_file_record(user_id, file_record)
            saved_files.append({"filepath": target_path, "filename": file.filename})

        # 2. Gather all files from user's private directory
        all_user_files = []
        for fname in os.listdir(user_upload_dir):
            fpath = os.path.join(user_upload_dir, fname)
            if os.path.isfile(fpath):
                all_user_files.append({"filepath": fpath, "filename": fname})

        if not all_user_files:
            all_user_files = saved_files

        # 3. Automatically run multimodal fusion pipeline
        analysis = analyze_any_uploaded_datasets(all_user_files)

        # 4. Save analysis snapshot into user's isolated database
        analysis_id = user_db_manager.save_user_analysis(user_id, analysis)
        analysis["analysisId"] = analysis_id
        analysis["userDb"] = f"user_{user_id[:8]}.db"

        # 5. Fetch updated stats and file list
        db_stats = user_db_manager.get_user_db_stats(user_id)
        user_files = user_db_manager.get_user_files(user_id)

        return {
            "success": True,
            "analysis": analysis,
            "stats": db_stats,
            "files": user_files,
            "message": f"Successfully analyzed {len(saved_files)} new live file(s) and updated dashboard."
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Auto-analysis pipeline failed: {str(e)}")


@app.get("/api/user/dashboard-latest")
def get_user_latest_dashboard(authorization: Optional[str] = Header(None)):
    """
    Retrieves the latest auto-analysis dashboard snapshot from the user's isolated database.
    If the user has no uploaded files and no registered paths, returns analysis: None (empty state).
    """
    user = get_current_user_or_401(authorization)
    user_id = user["userId"]

    user_upload_dir = user_db_manager.get_user_upload_dir(user_id)
    user_files = user_db_manager.get_user_files(user_id)
    all_watched = user_db_manager.get_watched_file_paths(user_id)

    # Check for active file records (uploaded or watched)
    file_records = []
    if os.path.exists(user_upload_dir):
        for fname in os.listdir(user_upload_dir):
            fpath = os.path.join(user_upload_dir, fname)
            if os.path.isfile(fpath):
                file_records.append({"filepath": fpath, "filename": fname})

    for w in all_watched:
        if os.path.isfile(w["filePath"]):
            file_records.append({"filepath": w["filePath"], "filename": w["filename"]})

    # If user has NO active files or watched paths, analysis MUST be None!
    if not file_records:
        user_db_manager.clear_user_analyses(user_id)
        analysis = None
    else:
        analysis = user_db_manager.get_latest_user_analysis(user_id)
        if not analysis:
            analysis = analyze_any_uploaded_datasets(file_records)
            analysis_id = user_db_manager.save_user_analysis(user_id, analysis)
            analysis["analysisId"] = analysis_id

    db_stats = user_db_manager.get_user_db_stats(user_id)

    return {
        "analysis": analysis,
        "stats": db_stats,
        "files": user_files,
        "user": {
            "userId": user["userId"],
            "email": user["email"],
            "fullName": user["fullName"],
            "organization": user["organization"],
            "role": user["role"]
        }
    }


@app.get("/api/user/files")
def get_user_uploaded_files(authorization: Optional[str] = Header(None)):
    """
    Returns files cataloged in user's isolated database.
    """
    user = get_current_user_or_401(authorization)
    files = user_db_manager.get_user_files(user["userId"])
    return {"files": files}


@app.get("/api/user/db-stats")
def get_user_database_stats(authorization: Optional[str] = Header(None)):
    """
    Returns metadata and disk storage details about the user's isolated SQLite database.
    """
    user = get_current_user_or_401(authorization)
    return user_db_manager.get_user_db_stats(user["userId"])


@app.post("/api/user/simulate-live-stream")
def simulate_user_live_stream(req: LiveTelemetryRequest, authorization: Optional[str] = Header(None)):
    """
    Simulates real-time incoming live IoT streaming data into the user's isolated DB.
    """
    user = get_current_user_or_401(authorization)
    user_id = user["userId"]

    user_db_manager.insert_live_telemetry(user_id, {
        "source": "Live Edge Node #04",
        "state": req.state or "Maharashtra",
        "temperature": req.temperature or 24.1,
        "humidity": req.humidity or 87.5,
        "active_cases": req.active_cases or 540,
        "search_interest": req.search_interest or 88
    })

    db_stats = user_db_manager.get_user_db_stats(user_id)
    return {
        "success": True,
        "message": f"Real-time packet ingested into user database {db_stats.get('dbName')}",
        "stats": db_stats
    }


@app.post("/api/user/reset-data")
def reset_user_data(authorization: Optional[str] = Header(None)):
    """
    Clears all uploaded datasets, watched file paths, telemetry, and analysis snapshots
    from the user's isolated database and private storage, returning to clean zero-state.
    """
    user = get_current_user_or_401(authorization)
    user_id = user["userId"]
    user_db_manager.reset_user_database(user_id)
    db_stats = user_db_manager.get_user_db_stats(user_id)
    return {
        "success": True,
        "message": "All database records, monitored paths, and uploaded files have been reset.",
        "analysis": None,
        "files": [],
        "watchedPaths": [],
        "stats": db_stats
    }


# =====================================================================
# WATCHED LOCAL FILE PATHS & AUTOMATIC REAL-TIME RE-ANALYSIS
# =====================================================================

class RegisterWatchedPathsRequest(BaseModel):
    paths: List[str]


class SimulateFileUpdateRequest(BaseModel):
    file_path: Optional[str] = None


@app.get("/api/sample-paths")
def get_sample_dataset_paths():
    """
    Returns absolute local paths of the sample datasets in the repository
    for instant 1-click testing in the file path watcher.
    """
    paths = []
    if os.path.exists(DATASET_DIR):
        for fname in os.listdir(DATASET_DIR):
            fpath = os.path.join(DATASET_DIR, fname)
            if os.path.isfile(fpath):
                meta = inspect_file(fpath, fname)
                paths.append({
                    "filename": fname,
                    "absolutePath": fpath,
                    "modality": meta.get("modality", "tabular"),
                    "size": os.path.getsize(fpath)
                })
    return {"samplePaths": paths}


@app.get("/api/user/watched-paths")
def get_user_watched_paths(authorization: Optional[str] = Header(None)):
    """
    Returns the list of local file paths being monitored for the user.
    """
    user = get_current_user_or_401(authorization)
    paths = user_db_manager.get_watched_file_paths(user["userId"])
    return {"watchedPaths": paths}


@app.post("/api/user/watched-paths")
def register_user_watched_paths(req: RegisterWatchedPathsRequest, authorization: Optional[str] = Header(None)):
    """
    Registers one or more local file paths into the user's isolated database
    and automatically executes the multimodal analysis pipeline immediately.
    """
    user = get_current_user_or_401(authorization)
    user_id = user["userId"]

    try:
        added_paths = []
        invalid_paths = []

        for raw_p in req.paths:
            p = raw_p.strip().strip('"').strip("'")
            if not p:
                continue
            # Check relative path resolution
            if not os.path.isabs(p):
                p = os.path.abspath(os.path.join(BASE_DIR, p))

            if os.path.isdir(p):
                # Add all files in directory
                for root, _, files in os.walk(p):
                    for f in files:
                        full_p = os.path.join(root, f)
                        meta = inspect_file(full_p, f)
                        user_db_manager.add_watched_file_path(user_id, full_p, meta)
                        added_paths.append(full_p)
            elif os.path.isfile(p):
                fname = os.path.basename(p)
                meta = inspect_file(p, fname)
                user_db_manager.add_watched_file_path(user_id, p, meta)
                added_paths.append(p)
            else:
                invalid_paths.append(p)

        # Gather all watched paths for analysis
        all_watched = user_db_manager.get_watched_file_paths(user_id)
        file_records = []
        for w in all_watched:
            if os.path.isfile(w["filePath"]):
                file_records.append({"filepath": w["filePath"], "filename": w["filename"]})

        # Also include any uploaded files from private storage
        user_upload_dir = user_db_manager.get_user_upload_dir(user_id)
        if os.path.exists(user_upload_dir):
            for fname in os.listdir(user_upload_dir):
                fpath = os.path.join(user_upload_dir, fname)
                if os.path.isfile(fpath):
                    file_records.append({"filepath": fpath, "filename": fname})

        # Execute multimodal fusion analysis automatically
        analysis = None
        if file_records:
            analysis = analyze_any_uploaded_datasets(file_records)
            analysis_id = user_db_manager.save_user_analysis(user_id, analysis)
            analysis["analysisId"] = analysis_id

            # Update timestamps for watched files
            for w in all_watched:
                if os.path.isfile(w["filePath"]):
                    user_db_manager.update_watched_file_status(
                        user_id, 
                        w["filePath"], 
                        os.path.getmtime(w["filePath"]), 
                        os.path.getsize(w["filePath"])
                    )

        db_stats = user_db_manager.get_user_db_stats(user_id)

        return {
            "success": True,
            "message": f"Successfully registered {len(added_paths)} path(s) and executed auto-analysis.",
            "addedPaths": added_paths,
            "invalidPaths": invalid_paths,
            "watchedPaths": user_db_manager.get_watched_file_paths(user_id),
            "analysis": analysis,
            "stats": db_stats
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Path Error: {str(e)}")


@app.delete("/api/user/watched-paths/{path_id}")
def remove_user_watched_path(path_id: int, authorization: Optional[str] = Header(None)):
    """
    Removes a monitored file path from the user's isolated database.
    """
    user = get_current_user_or_401(authorization)
    user_id = user["userId"]
    user_db_manager.remove_watched_file_path(user_id, path_id)
    remaining_watched = user_db_manager.get_watched_file_paths(user_id)

    user_upload_dir = user_db_manager.get_user_upload_dir(user_id)
    file_records = []
    for w in remaining_watched:
        if os.path.isfile(w["filePath"]):
            file_records.append({"filepath": w["filePath"], "filename": w["filename"]})

    if os.path.exists(user_upload_dir):
        for fname in os.listdir(user_upload_dir):
            fpath = os.path.join(user_upload_dir, fname)
            if os.path.isfile(fpath):
                file_records.append({"filepath": fpath, "filename": fname})

    analysis = None
    if file_records:
        analysis = analyze_any_uploaded_datasets(file_records)
        analysis_id = user_db_manager.save_user_analysis(user_id, analysis)
        analysis["analysisId"] = analysis_id
    else:
        user_db_manager.clear_user_analyses(user_id)

    db_stats = user_db_manager.get_user_db_stats(user_id)

    return {
        "success": True,
        "watchedPaths": remaining_watched,
        "analysis": analysis,
        "stats": db_stats
    }


@app.post("/api/user/watched-paths/check-and-auto-analyze")
def check_paths_and_auto_analyze(authorization: Optional[str] = Header(None)):
    """
    PRIMARY LIVE AUTO-UPDATE ENGINE:
    Checks if any registered file path has been modified on disk (new mtime or size).
    If updated: automatically executes multimodal fusion analysis and updates the user's dashboard!
    If unchanged: returns hasUpdates: False.
    """
    user = get_current_user_or_401(authorization)
    user_id = user["userId"]

    watched = user_db_manager.get_watched_file_paths(user_id)
    updated_files = []

    for w in watched:
        p = w["filePath"]
        if os.path.exists(p):
            current_mtime = os.path.getmtime(p)
            current_size = os.path.getsize(p)
            # Check if file has changed since last analysis
            if w.get("isUpdated") or current_mtime > (w.get("lastModified") or 0) or current_size != (w.get("storedSize") or 0):
                updated_files.append(w)

    if not updated_files:
        return {
            "hasUpdates": False,
            "message": "All watched files are up-to-date.",
            "stats": user_db_manager.get_user_db_stats(user_id)
        }

    # Files changed! Automatically re-run the entire pipeline
    file_records = []
    for w in watched:
        if os.path.isfile(w["filePath"]):
            file_records.append({"filepath": w["filePath"], "filename": w["filename"]})

    # Include any private uploads as well
    user_upload_dir = user_db_manager.get_user_upload_dir(user_id)
    if os.path.exists(user_upload_dir):
        for fname in os.listdir(user_upload_dir):
            fpath = os.path.join(user_upload_dir, fname)
            if os.path.isfile(fpath):
                file_records.append({"filepath": fpath, "filename": fname})

    analysis = analyze_any_uploaded_datasets(file_records)
    analysis_id = user_db_manager.save_user_analysis(user_id, analysis)
    analysis["analysisId"] = analysis_id

    # Update stored timestamps
    for w in watched:
        p = w["filePath"]
        if os.path.exists(p):
            user_db_manager.update_watched_file_status(
                user_id,
                p,
                os.path.getmtime(p),
                os.path.getsize(p)
            )

    return {
        "hasUpdates": True,
        "message": f"Detected live changes in {len(updated_files)} file(s). Dashboard updated automatically.",
        "updatedFileNames": [u["filename"] for u in updated_files],
        "analysis": analysis,
        "watchedPaths": user_db_manager.get_watched_file_paths(user_id),
        "stats": user_db_manager.get_user_db_stats(user_id)
    }


@app.post("/api/user/watched-paths/simulate-file-update")
def simulate_watched_file_update(req: SimulateFileUpdateRequest, authorization: Optional[str] = Header(None)):
    """
    Appends a new live reading into a watched test file to verify automatic change detection.
    """
    user = get_current_user_or_401(authorization)
    user_id = user["userId"]

    # Target path
    target_path = req.file_path
    if not target_path:
        watched = user_db_manager.get_watched_file_paths(user_id)
        # Find first online CSV
        for w in watched:
            if w["exists"] and w["filename"].endswith(".csv"):
                target_path = w["filePath"]
                break

    if not target_path or not os.path.exists(target_path):
        # Create a sample live test file in user uploads folder if none exists
        user_upload_dir = user_db_manager.get_user_upload_dir(user_id)
        target_path = os.path.join(user_upload_dir, "live_watched_telemetry.csv")
        if not os.path.exists(target_path):
            with open(target_path, "w", encoding="utf-8") as f:
                f.write("Date,ActiveCases,Temperature,Humidity,PublicQueries\n")
                f.write("2024-03-01,150,21.5,74.2,40\n")
        # Ensure it's registered
        meta = inspect_file(target_path, "live_watched_telemetry.csv")
        user_db_manager.add_watched_file_path(user_id, target_path, meta)

    # Append a simulated line with current timestamp
    now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    with open(target_path, "a", encoding="utf-8") as f:
        f.write(f"{now_str},550,25.4,88.2,95\n")

    return {
        "success": True,
        "message": f"Appended new live record to '{os.path.basename(target_path)}'. Watcher will auto-analyze now!",
        "targetPath": target_path
    }


# =====================================================================
# FEDERATED LEARNING & ORCHESTRATION PLATFORM API ENDPOINTS
# =====================================================================
from src.federated import federated_orchestrator

class FederatedTrainRoundRequest(BaseModel):
    epochs_per_client: Optional[int] = 2
    lr: Optional[float] = 0.05
    dp_enabled: Optional[bool] = True
    clip_norm: Optional[float] = 1.0
    noise_multiplier: Optional[float] = 1.1
    enable_secagg: Optional[bool] = True
    defense_algorithm: Optional[str] = "multi_krum"
    byzantine_ratio: Optional[float] = 0.0
    attack_type: Optional[str] = "sign_flip"

class FederatedBenchmarkRequest(BaseModel):
    rounds_per_config: Optional[int] = 5

@app.get("/api/federated/network")
@app.get("/api/edge/network")
def get_federated_network():
    """Returns network topology, autonomous state nodes, and data ownership guarantees."""
    return federated_orchestrator.get_network_topology()

@app.post("/api/federated/train-round")
@app.post("/api/edge/train-round")
def run_federated_training_round(req: Optional[FederatedTrainRoundRequest] = None):
    """Executes a single coordinated federated learning round with DP-SGD, SecAgg, and Byzantine filtering."""
    r = req or FederatedTrainRoundRequest()
    return federated_orchestrator.train_round(
        epochs_per_client=r.epochs_per_client or 2,
        lr=r.lr or 0.05,
        dp_enabled=r.dp_enabled if r.dp_enabled is not None else True,
        clip_norm=r.clip_norm or 1.0,
        noise_multiplier=r.noise_multiplier or 1.1,
        enable_secagg=r.enable_secagg if r.enable_secagg is not None else True,
        defense_algorithm=r.defense_algorithm or "multi_krum",
        byzantine_ratio=r.byzantine_ratio or 0.0,
        attack_type=r.attack_type or "sign_flip"
    )

@app.post("/api/federated/run-benchmark")
@app.post("/api/edge/run-benchmark")
def run_federated_benchmark(req: Optional[FederatedBenchmarkRequest] = None):
    """Executes comparative 5-configuration research benchmark."""
    rounds = req.rounds_per_config if req and req.rounds_per_config else 5
    return federated_orchestrator.run_benchmark(rounds_per_config=rounds)

@app.get("/api/federated/causal-analysis")
@app.get("/api/edge/causal-analysis")
def get_federated_causal_analysis(
    treatment: str = "temp",
    outcome: str = "active_cases"
):
    """Executes causal inference backdoor adjustment, ATE, and refutation testing."""
    return federated_orchestrator.run_causal_analysis(treatment=treatment, outcome=outcome)

@app.get("/api/federated/mlops-registry")
@app.get("/api/edge/mlops-registry")
def get_federated_mlops_registry():
    """Returns MLOps model registry, parameter versions, and round audit logs."""
    return federated_orchestrator.get_mlops_status()

@app.post("/api/federated/reset")
@app.post("/api/edge/reset")
def reset_federated_network():
    """Resets round counters and client weights."""
    return federated_orchestrator.reset()


@app.post("/api/federated/upload-node-data")
@app.post("/api/edge/upload-node-data")
async def upload_decentralized_node_data(
    file: UploadFile = File(...),
    node_id: str = Form(...),
    node_name: Optional[str] = Form(None),
    region: Optional[str] = Form(None)
):
    """
    Directly uploads and ingests a dataset (Text, Image, Sensor, Tabular)
    into a sovereign decentralized edge node partition.
    """
    content = await file.read()
    result = federated_orchestrator.upload_node_dataset(
        node_id=node_id,
        filepath_or_bytes=content,
        filename=file.filename,
        node_name=node_name,
        region=region
    )
    return result


class DecentralizedExploreRequest(BaseModel):
    file_names: Optional[List[str]] = []
    rows: Optional[List[dict]] = []
    epochs: Optional[int] = 2
    lr: Optional[float] = 0.05
    clip_norm: Optional[float] = 1.0
    noise_multiplier: Optional[float] = 1.1
    simulate_byzantine: Optional[bool] = False


@app.post("/api/decentralized/explore-uploaded")
def api_explore_uploaded_dataset(req: Optional[DecentralizedExploreRequest] = None):
    """
    Executes decentralized federated exploration exclusively on the uploaded dataset.
    Partitions the uploaded data into sovereign edge shards, executes DP-SGD,
    attention-aligned multimodal cross-attention fusion, Multi-Krum defense,
    and returns comprehensive global evaluation metrics.
    """
    from src.federated.uploaded_explorer import explore_uploaded_dataset
    r = req or DecentralizedExploreRequest()

    file_records = []
    if r.file_names:
        for fname in r.file_names:
            p_up = os.path.join(UPLOAD_DIR, fname)
            p_data = os.path.join(DATASET_DIR, fname)
            if os.path.exists(p_up):
                file_records.append({"filepath": p_up, "filename": fname})
            elif os.path.exists(p_data):
                file_records.append({"filepath": p_data, "filename": fname})

    config = {
        "epochs": r.epochs or 2,
        "lr": r.lr or 0.05,
        "clip_norm": r.clip_norm or 1.0,
        "noise_multiplier": r.noise_multiplier or 1.1,
        "simulate_byzantine": r.simulate_byzantine or False
    }

    return explore_uploaded_dataset(file_records=file_records, rows=r.rows, config=config)


# Mount compiled React frontend
if os.path.exists(FRONTEND_DIST):
    app.mount("/assets", StaticFiles(directory=os.path.join(FRONTEND_DIST, "assets")), name="assets")

    @app.get("/{full_path:path}")
    async def serve_react_app(full_path: str):
        if full_path.startswith("api"):
            raise HTTPException(status_code=404, detail="API route not found")
        file_path = os.path.join(FRONTEND_DIST, full_path)
        if os.path.isfile(file_path):
            return FileResponse(file_path)
        return FileResponse(os.path.join(FRONTEND_DIST, "index.html"))


if __name__ == "__main__":
    import uvicorn
    print("=" * 70)
    print("STARTING ATTENTION ALIGNED MULTIMODAL FUSION SERVER ON http://localhost:8000")
    print("Integrating Text, Image, Sensor, and Tabular Signals in Decentralized Systems")
    print("=" * 70)
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=False)
