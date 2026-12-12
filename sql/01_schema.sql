-- =============================================================================
-- SYSTEM: Cross-Modal Attention Alignment for Heterogeneous Signal Fusion
-- PURPOSE: Production PostgreSQL Database Schema (3NF + JSONB Semi-Structured)
-- COMPATIBILITY: PostgreSQL 14+
-- =============================================================================

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- Clean drop for idempotent initialization
DROP TABLE IF EXISTS model_versions CASCADE;
DROP TABLE IF EXISTS pipeline_stages CASCADE;
DROP TABLE IF EXISTS pipeline_runs CASCADE;
DROP TABLE IF EXISTS insights CASCADE;
DROP TABLE IF EXISTS dashboards CASCADE;
DROP TABLE IF EXISTS visualizations CASCADE;
DROP TABLE IF EXISTS explainability_results CASCADE;
DROP TABLE IF EXISTS predictions CASCADE;
DROP TABLE IF EXISTS model_evaluations CASCADE;
DROP TABLE IF EXISTS model_runs CASCADE;
DROP TABLE IF EXISTS data_splits CASCADE;
DROP TABLE IF EXISTS experiments CASCADE;
DROP TABLE IF EXISTS fusion_runs CASCADE;
DROP TABLE IF EXISTS attention_weights CASCADE;
DROP TABLE IF EXISTS attention_alignment_runs CASCADE;
DROP TABLE IF EXISTS alignment_runs CASCADE;
DROP TABLE IF EXISTS features CASCADE;
DROP TABLE IF EXISTS tableau_worksheets CASCADE;
DROP TABLE IF EXISTS tableau_workbooks CASCADE;
DROP TABLE IF EXISTS tabular_processing CASCADE;
DROP TABLE IF EXISTS sensor_processing CASCADE;
DROP TABLE IF EXISTS image_processing CASCADE;
DROP TABLE IF EXISTS text_processing CASCADE;
DROP TABLE IF EXISTS dataset_versions CASCADE;
DROP TABLE IF EXISTS data_cleaning_runs CASCADE;
DROP TABLE IF EXISTS data_quality_reports CASCADE;
DROP TABLE IF EXISTS datasets CASCADE;
DROP TABLE IF EXISTS uploaded_files CASCADE;
DROP TABLE IF EXISTS projects CASCADE;
DROP TABLE IF EXISTS users CASCADE;

-- =============================================================================
-- 1. USER MANAGEMENT
-- =============================================================================
CREATE TABLE users (
    user_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(50) NOT NULL CHECK (role IN ('admin', 'researcher', 'user')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- =============================================================================
-- 2. PROJECT MANAGEMENT
-- =============================================================================
CREATE TABLE projects (
    project_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    project_name VARCHAR(255) NOT NULL,
    description TEXT,
    research_title VARCHAR(500) NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'completed', 'archived', 'paused')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- =============================================================================
-- 3. FILE UPLOAD MANAGEMENT
-- =============================================================================
CREATE TABLE uploaded_files (
    file_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID NOT NULL REFERENCES projects(project_id) ON DELETE CASCADE,
    original_filename VARCHAR(500) NOT NULL,
    stored_filename VARCHAR(500) NOT NULL,
    file_path VARCHAR(1000) NOT NULL,
    file_size BIGINT NOT NULL,
    file_extension VARCHAR(50) NOT NULL,
    mime_type VARCHAR(100) NOT NULL,
    detected_modality VARCHAR(50) NOT NULL CHECK (detected_modality IN ('text', 'image', 'sensor', 'tabular', 'tableau', 'unknown')),
    upload_status VARCHAR(50) NOT NULL DEFAULT 'completed' CHECK (upload_status IN ('pending', 'uploading', 'completed', 'failed', 'quarantined')),
    checksum VARCHAR(128) NOT NULL,
    uploaded_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- =============================================================================
-- 4. DATASET MANAGEMENT
-- =============================================================================
CREATE TABLE datasets (
    dataset_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    file_id UUID REFERENCES uploaded_files(file_id) ON DELETE SET NULL,
    project_id UUID NOT NULL REFERENCES projects(project_id) ON DELETE CASCADE,
    dataset_name VARCHAR(255) NOT NULL,
    dataset_version VARCHAR(50) NOT NULL DEFAULT 'v1.0',
    number_of_rows BIGINT,
    number_of_columns INT,
    target_column VARCHAR(255),
    dataset_type VARCHAR(50) NOT NULL CHECK (dataset_type IN ('text', 'image', 'sensor', 'tabular', 'multimodal')),
    description TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- =============================================================================
-- 5. DATA QUALITY / VALIDATION
-- =============================================================================
CREATE TABLE data_quality_reports (
    quality_report_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    dataset_id UUID NOT NULL REFERENCES datasets(dataset_id) ON DELETE CASCADE,
    total_rows BIGINT NOT NULL,
    total_columns INT NOT NULL,
    missing_values BIGINT NOT NULL DEFAULT 0,
    duplicate_records BIGINT NOT NULL DEFAULT 0,
    invalid_records BIGINT NOT NULL DEFAULT 0,
    outlier_count BIGINT NOT NULL DEFAULT 0,
    invalid_data_types JSONB NOT NULL DEFAULT '{}'::jsonb,
    quality_score NUMERIC(5, 2) NOT NULL CHECK (quality_score >= 0.00 AND quality_score <= 100.00),
    validation_status VARCHAR(50) NOT NULL CHECK (validation_status IN ('passed', 'warning', 'failed')),
    detailed_metrics JSONB DEFAULT '{}'::jsonb,
    generated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- =============================================================================
-- 6. DATA CLEANING
-- =============================================================================
CREATE TABLE data_cleaning_runs (
    cleaning_run_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    dataset_id UUID NOT NULL REFERENCES datasets(dataset_id) ON DELETE CASCADE,
    operation_name VARCHAR(255) NOT NULL,
    operation_type VARCHAR(100) NOT NULL CHECK (operation_type IN (
        'missing_value_handling', 'duplicate_removal', 'outlier_handling', 
        'categorical_encoding', 'numerical_scaling', 'normalization', 
        'text_cleaning', 'image_preprocessing', 'timestamp_alignment', 'other'
    )),
    description TEXT,
    rows_before BIGINT NOT NULL,
    rows_after BIGINT NOT NULL,
    columns_before INT NOT NULL,
    columns_after INT NOT NULL,
    parameters JSONB NOT NULL DEFAULT '{}'::jsonb,
    status VARCHAR(50) NOT NULL CHECK (status IN ('success', 'failed', 'running')),
    executed_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- =============================================================================
-- 7. DATASET VERSIONS
-- =============================================================================
CREATE TABLE dataset_versions (
    version_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    dataset_id UUID NOT NULL REFERENCES datasets(dataset_id) ON DELETE CASCADE,
    version_number VARCHAR(50) NOT NULL,
    parent_version_id UUID REFERENCES dataset_versions(version_id) ON DELETE SET NULL,
    storage_path VARCHAR(1000) NOT NULL,
    preprocessing_status VARCHAR(50) NOT NULL CHECK (preprocessing_status IN ('raw', 'cleaned', 'normalized', 'aligned', 'final')),
    metadata JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_dataset_version UNIQUE (dataset_id, version_number)
);

-- =============================================================================
-- 8. TEXT PROCESSING
-- =============================================================================
CREATE TABLE text_processing (
    text_processing_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    dataset_id UUID NOT NULL REFERENCES datasets(dataset_id) ON DELETE CASCADE,
    preprocessing_method VARCHAR(255) NOT NULL,
    tokenizer VARCHAR(100) NOT NULL,
    language VARCHAR(50) NOT NULL DEFAULT 'en',
    total_documents BIGINT NOT NULL,
    total_tokens BIGINT NOT NULL,
    keywords JSONB NOT NULL DEFAULT '[]'::jsonb,
    embedding_model VARCHAR(100) NOT NULL,
    embedding_dimension INT NOT NULL,
    output_path VARCHAR(1000) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- =============================================================================
-- 9. IMAGE PROCESSING
-- =============================================================================
CREATE TABLE image_processing (
    image_processing_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    dataset_id UUID NOT NULL REFERENCES datasets(dataset_id) ON DELETE CASCADE,
    preprocessing_method VARCHAR(255) NOT NULL,
    image_width INT NOT NULL,
    image_height INT NOT NULL,
    image_format VARCHAR(50) NOT NULL,
    image_encoder VARCHAR(100) NOT NULL,
    embedding_model VARCHAR(100) NOT NULL,
    embedding_dimension INT NOT NULL,
    output_path VARCHAR(1000) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- =============================================================================
-- 10. SENSOR / TIME-SERIES PROCESSING
-- =============================================================================
CREATE TABLE sensor_processing (
    sensor_processing_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    dataset_id UUID NOT NULL REFERENCES datasets(dataset_id) ON DELETE CASCADE,
    timestamp_column VARCHAR(100) NOT NULL,
    location_column VARCHAR(100),
    sampling_frequency VARCHAR(50),
    missing_values_handled BOOLEAN NOT NULL DEFAULT TRUE,
    outliers_handled BOOLEAN NOT NULL DEFAULT TRUE,
    resampling_method VARCHAR(100),
    normalization_method VARCHAR(100),
    feature_extraction_method VARCHAR(100),
    statistical_summary JSONB DEFAULT '{}'::jsonb,
    output_path VARCHAR(1000) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- =============================================================================
-- 11. TABULAR DATA PROCESSING
-- =============================================================================
CREATE TABLE tabular_processing (
    tabular_processing_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    dataset_id UUID NOT NULL REFERENCES datasets(dataset_id) ON DELETE CASCADE,
    numerical_columns JSONB NOT NULL DEFAULT '[]'::jsonb,
    categorical_columns JSONB NOT NULL DEFAULT '[]'::jsonb,
    date_columns JSONB NOT NULL DEFAULT '[]'::jsonb,
    target_column VARCHAR(100),
    encoding_method VARCHAR(100),
    scaling_method VARCHAR(100),
    feature_selection_method VARCHAR(100),
    output_path VARCHAR(1000) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- =============================================================================
-- 12. TABLEAU PROCESSING
-- =============================================================================
CREATE TABLE tableau_workbooks (
    tableau_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    file_id UUID NOT NULL REFERENCES uploaded_files(file_id) ON DELETE CASCADE,
    workbook_name VARCHAR(255) NOT NULL,
    workbook_version VARCHAR(50),
    number_of_worksheets INT NOT NULL DEFAULT 0,
    number_of_datasources INT NOT NULL DEFAULT 0,
    number_of_dimensions INT NOT NULL DEFAULT 0,
    number_of_measures INT NOT NULL DEFAULT 0,
    calculated_fields JSONB DEFAULT '[]'::jsonb,
    filters JSONB DEFAULT '[]'::jsonb,
    extracted_data_path VARCHAR(1000),
    metadata_path VARCHAR(1000),
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE tableau_worksheets (
    worksheet_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tableau_id UUID NOT NULL REFERENCES tableau_workbooks(tableau_id) ON DELETE CASCADE,
    worksheet_name VARCHAR(255) NOT NULL,
    datasource VARCHAR(255),
    dimensions JSONB DEFAULT '[]'::jsonb,
    measures JSONB DEFAULT '[]'::jsonb,
    filters JSONB DEFAULT '[]'::jsonb,
    chart_type VARCHAR(100)
);

-- =============================================================================
-- 13. FEATURE MANAGEMENT
-- =============================================================================
CREATE TABLE features (
    feature_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    dataset_id UUID NOT NULL REFERENCES datasets(dataset_id) ON DELETE CASCADE,
    modality VARCHAR(50) NOT NULL CHECK (modality IN ('text', 'image', 'sensor', 'tabular', 'spatial', 'temporal')),
    feature_name VARCHAR(255) NOT NULL,
    feature_type VARCHAR(100) NOT NULL CHECK (feature_type IN (
        'text_embedding', 'image_embedding', 'sensor_feature', 
        'tabular_feature', 'spatial_feature', 'temporal_feature'
    )),
    dimension INT NOT NULL,
    extraction_method VARCHAR(255) NOT NULL,
    feature_path VARCHAR(1000) NOT NULL,
    metadata JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- =============================================================================
-- 14. TEMPORAL / SPATIAL ALIGNMENT
-- =============================================================================
CREATE TABLE alignment_runs (
    alignment_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID NOT NULL REFERENCES projects(project_id) ON DELETE CASCADE,
    alignment_type VARCHAR(50) NOT NULL CHECK (alignment_type IN ('temporal', 'spatial', 'temporal_spatial')),
    time_column VARCHAR(100),
    location_column VARCHAR(100),
    time_window VARCHAR(50),
    geographic_resolution VARCHAR(50),
    alignment_method VARCHAR(100) NOT NULL,
    input_datasets JSONB NOT NULL DEFAULT '[]'::jsonb,
    output_dataset UUID REFERENCES datasets(dataset_id) ON DELETE SET NULL,
    status VARCHAR(50) NOT NULL CHECK (status IN ('pending', 'running', 'completed', 'failed')),
    aligned_records_count BIGINT DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- =============================================================================
-- 15. CROSS-MODAL ATTENTION ALIGNMENT (CORE RESEARCH NOVELTY)
-- =============================================================================
CREATE TABLE attention_alignment_runs (
    attention_run_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID NOT NULL REFERENCES projects(project_id) ON DELETE CASCADE,
    alignment_id UUID REFERENCES alignment_runs(alignment_id) ON DELETE SET NULL,
    model_name VARCHAR(255) NOT NULL,
    attention_type VARCHAR(100) NOT NULL,
    input_modalities JSONB NOT NULL DEFAULT '[]'::jsonb,
    embedding_dimension INT NOT NULL,
    number_of_attention_heads INT NOT NULL,
    training_epochs INT NOT NULL,
    learning_rate NUMERIC(10, 6) NOT NULL,
    loss_function VARCHAR(100) NOT NULL,
    output_embedding_path VARCHAR(1000) NOT NULL,
    status VARCHAR(50) NOT NULL CHECK (status IN ('pending', 'training', 'completed', 'failed')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE attention_weights (
    attention_weight_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    attention_run_id UUID NOT NULL REFERENCES attention_alignment_runs(attention_run_id) ON DELETE CASCADE,
    source_modality VARCHAR(50) NOT NULL,
    target_modality VARCHAR(50) NOT NULL,
    source_feature VARCHAR(255),
    target_feature VARCHAR(255),
    attention_score NUMERIC(6, 4) NOT NULL CHECK (attention_score >= 0.0000 AND attention_score <= 1.0000),
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- =============================================================================
-- 16. MULTIMODAL FUSION
-- =============================================================================
CREATE TABLE fusion_runs (
    fusion_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID NOT NULL REFERENCES projects(project_id) ON DELETE CASCADE,
    attention_run_id UUID NOT NULL REFERENCES attention_alignment_runs(attention_run_id) ON DELETE CASCADE,
    fusion_type VARCHAR(50) NOT NULL CHECK (fusion_type IN ('early_fusion', 'late_fusion', 'hybrid_fusion')),
    input_modalities JSONB NOT NULL DEFAULT '[]'::jsonb,
    fusion_method VARCHAR(100) NOT NULL,
    output_dimension INT NOT NULL,
    output_path VARCHAR(1000) NOT NULL,
    status VARCHAR(50) NOT NULL CHECK (status IN ('pending', 'running', 'completed', 'failed')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- =============================================================================
-- 17. MACHINE LEARNING EXPERIMENTS
-- =============================================================================
CREATE TABLE experiments (
    experiment_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID NOT NULL REFERENCES projects(project_id) ON DELETE CASCADE,
    dataset_id UUID REFERENCES datasets(dataset_id) ON DELETE SET NULL,
    experiment_name VARCHAR(255) NOT NULL,
    task_type VARCHAR(50) NOT NULL CHECK (task_type IN ('classification', 'regression', 'forecasting', 'anomaly_detection')),
    algorithm VARCHAR(100) NOT NULL,
    target_column VARCHAR(100) NOT NULL,
    feature_set JSONB NOT NULL DEFAULT '[]'::jsonb,
    train_ratio NUMERIC(4, 2) NOT NULL DEFAULT 0.70,
    validation_ratio NUMERIC(4, 2) NOT NULL DEFAULT 0.15,
    test_ratio NUMERIC(4, 2) NOT NULL DEFAULT 0.15,
    random_seed INT NOT NULL DEFAULT 42,
    status VARCHAR(50) NOT NULL DEFAULT 'created' CHECK (status IN ('created', 'running', 'completed', 'failed')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_split_ratios CHECK ((train_ratio + validation_ratio + test_ratio) = 1.00)
);

-- =============================================================================
-- 18. DATA SPLITS
-- =============================================================================
CREATE TABLE data_splits (
    split_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    experiment_id UUID NOT NULL REFERENCES experiments(experiment_id) ON DELETE CASCADE,
    dataset_id UUID NOT NULL REFERENCES datasets(dataset_id) ON DELETE CASCADE,
    split_type VARCHAR(50) NOT NULL CHECK (split_type IN ('training', 'validation', 'testing')),
    number_of_records BIGINT NOT NULL,
    percentage NUMERIC(5, 2) NOT NULL,
    storage_path VARCHAR(1000) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- =============================================================================
-- 19. MODEL RUNS (TRAINING)
-- =============================================================================
CREATE TABLE model_runs (
    model_run_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    experiment_id UUID NOT NULL REFERENCES experiments(experiment_id) ON DELETE CASCADE,
    model_name VARCHAR(255) NOT NULL,
    algorithm VARCHAR(100) NOT NULL,
    version VARCHAR(50) NOT NULL DEFAULT 'v1.0',
    hyperparameters JSONB NOT NULL DEFAULT '{}'::jsonb,
    training_time NUMERIC(10, 2), -- in seconds
    epochs INT,
    batch_size INT,
    learning_rate NUMERIC(10, 6),
    training_loss NUMERIC(10, 6),
    model_path VARCHAR(1000) NOT NULL,
    status VARCHAR(50) NOT NULL CHECK (status IN ('training', 'completed', 'failed')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- =============================================================================
-- 20. MODEL EVALUATION
-- =============================================================================
CREATE TABLE model_evaluations (
    evaluation_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    model_run_id UUID NOT NULL REFERENCES model_runs(model_run_id) ON DELETE CASCADE,
    split_id UUID REFERENCES data_splits(split_id) ON DELETE SET NULL,
    accuracy NUMERIC(6, 4),
    precision NUMERIC(6, 4),
    recall NUMERIC(6, 4),
    f1_score NUMERIC(6, 4),
    roc_auc NUMERIC(6, 4),
    mae NUMERIC(10, 4),
    mse NUMERIC(10, 4),
    rmse NUMERIC(10, 4),
    r2_score NUMERIC(6, 4),
    confusion_matrix_path VARCHAR(1000),
    evaluation_time NUMERIC(10, 2),
    metrics_json JSONB DEFAULT '{}'::jsonb,
    evaluated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- =============================================================================
-- 21. PREDICTIONS
-- =============================================================================
CREATE TABLE predictions (
    prediction_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    model_run_id UUID NOT NULL REFERENCES model_runs(model_run_id) ON DELETE CASCADE,
    dataset_id UUID REFERENCES datasets(dataset_id) ON DELETE SET NULL,
    record_id VARCHAR(100) NOT NULL,
    actual_value VARCHAR(255),
    predicted_value VARCHAR(255) NOT NULL,
    prediction_probability NUMERIC(6, 4),
    confidence_score NUMERIC(5, 2) NOT NULL CHECK (confidence_score >= 0.00 AND confidence_score <= 100.00),
    prediction_status VARCHAR(50) NOT NULL DEFAULT 'success' CHECK (prediction_status IN ('success', 'uncertain', 'failed')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- =============================================================================
-- 22. EXPLAINABILITY RESULTS
-- =============================================================================
CREATE TABLE explainability_results (
    explanation_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    model_run_id UUID NOT NULL REFERENCES model_runs(model_run_id) ON DELETE CASCADE,
    prediction_id UUID NOT NULL REFERENCES predictions(prediction_id) ON DELETE CASCADE,
    method VARCHAR(100) NOT NULL CHECK (method IN (
        'SHAP', 'attention_weights', 'feature_importance', 'permutation_importance', 'integrated_gradients'
    )),
    feature_importance JSONB NOT NULL DEFAULT '{}'::jsonb,
    modality_importance JSONB NOT NULL DEFAULT '{}'::jsonb,
    attention_importance JSONB DEFAULT '{}'::jsonb,
    explanation_text TEXT NOT NULL,
    confidence_score NUMERIC(5, 2) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- =============================================================================
-- 23. VISUALIZATION
-- =============================================================================
CREATE TABLE visualizations (
    visualization_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID NOT NULL REFERENCES projects(project_id) ON DELETE CASCADE,
    dataset_id UUID REFERENCES datasets(dataset_id) ON DELETE SET NULL,
    visualization_type VARCHAR(100) NOT NULL,
    chart_type VARCHAR(100) NOT NULL CHECK (chart_type IN (
        'Bar chart', 'Line chart', 'Pie chart', 'Scatter plot', 
        'Histogram', 'Heatmap', 'Geographic map', 'Time-series graph', 'Multimodal comparison'
    )),
    title VARCHAR(255) NOT NULL,
    x_axis VARCHAR(100),
    y_axis VARCHAR(100),
    filters JSONB DEFAULT '{}'::jsonb,
    configuration JSONB NOT NULL DEFAULT '{}'::jsonb,
    output_path VARCHAR(1000),
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- =============================================================================
-- 24. DASHBOARD MANAGEMENT
-- =============================================================================
CREATE TABLE dashboards (
    dashboard_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID NOT NULL REFERENCES projects(project_id) ON DELETE CASCADE,
    dashboard_name VARCHAR(255) NOT NULL,
    dashboard_type VARCHAR(100) NOT NULL CHECK (dashboard_type IN ('Plotly', 'Dash', 'Tableau', 'Power BI', 'Custom React')),
    description TEXT,
    dashboard_url VARCHAR(1000),
    layout_config JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- =============================================================================
-- 25. INSIGHTS / FINAL RESULTS
-- =============================================================================
CREATE TABLE insights (
    insight_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID NOT NULL REFERENCES projects(project_id) ON DELETE CASCADE,
    experiment_id UUID REFERENCES experiments(experiment_id) ON DELETE SET NULL,
    model_run_id UUID REFERENCES model_runs(model_run_id) ON DELETE SET NULL,
    insight_type VARCHAR(100) NOT NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    evidence TEXT NOT NULL,
    confidence NUMERIC(5, 2) NOT NULL,
    recommendation TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- =============================================================================
-- 26. PIPELINE ORCHESTRATION (EXECUTION & STAGES)
-- =============================================================================
CREATE TABLE pipeline_runs (
    pipeline_run_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID NOT NULL REFERENCES projects(project_id) ON DELETE CASCADE,
    pipeline_name VARCHAR(255) NOT NULL,
    started_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMPTZ,
    current_stage VARCHAR(100) NOT NULL,
    status VARCHAR(50) NOT NULL CHECK (status IN ('running', 'completed', 'failed', 'cancelled')),
    error_message TEXT
);

CREATE TABLE pipeline_stages (
    stage_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    pipeline_run_id UUID NOT NULL REFERENCES pipeline_runs(pipeline_run_id) ON DELETE CASCADE,
    stage_order INT NOT NULL,
    stage_name VARCHAR(100) NOT NULL,
    start_time TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    end_time TIMESTAMPTZ,
    status VARCHAR(50) NOT NULL CHECK (status IN ('pending', 'running', 'completed', 'failed', 'skipped')),
    input_reference VARCHAR(500),
    output_reference VARCHAR(500),
    error_message TEXT
);

-- =============================================================================
-- 27. MODEL VERSIONING / MLFLOW INTEGRATION
-- =============================================================================
CREATE TABLE model_versions (
    model_version_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    model_run_id UUID NOT NULL REFERENCES model_runs(model_run_id) ON DELETE CASCADE,
    version_number VARCHAR(50) NOT NULL,
    model_path VARCHAR(1000) NOT NULL,
    framework VARCHAR(100) NOT NULL,
    parameters JSONB NOT NULL DEFAULT '{}'::jsonb,
    metrics JSONB NOT NULL DEFAULT '{}'::jsonb,
    deployment_status VARCHAR(50) NOT NULL DEFAULT 'staging' CHECK (deployment_status IN ('development', 'staging', 'production', 'archived')),
    mlflow_run_id VARCHAR(100),
    mlflow_artifact_uri VARCHAR(1000),
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- =============================================================================
-- PERFORMANCE INDEXES (B-TREE & GIN)
-- =============================================================================

-- Foreign Key & Join optimization
CREATE INDEX idx_projects_user_id ON projects(user_id);
CREATE INDEX idx_uploaded_files_project_id ON uploaded_files(project_id);
CREATE INDEX idx_uploaded_files_modality ON uploaded_files(detected_modality);
CREATE INDEX idx_datasets_project_id ON datasets(project_id);
CREATE INDEX idx_datasets_file_id ON datasets(file_id);
CREATE INDEX idx_quality_reports_dataset_id ON data_quality_reports(dataset_id);
CREATE INDEX idx_cleaning_runs_dataset_id ON data_cleaning_runs(dataset_id);
CREATE INDEX idx_features_dataset_modality ON features(dataset_id, modality);

-- Attention and Alignment Indexes
CREATE INDEX idx_alignment_runs_project ON alignment_runs(project_id);
CREATE INDEX idx_attention_runs_project ON attention_alignment_runs(project_id);
CREATE INDEX idx_attention_weights_run_id ON attention_weights(attention_run_id);
CREATE INDEX idx_attention_weights_modalities ON attention_weights(source_modality, target_modality);
CREATE INDEX idx_fusion_runs_attention_id ON fusion_runs(attention_run_id);

-- Experiment & Evaluation Indexes
CREATE INDEX idx_experiments_project_id ON experiments(project_id);
CREATE INDEX idx_data_splits_experiment_id ON data_splits(experiment_id);
CREATE INDEX idx_model_runs_experiment_id ON model_runs(experiment_id);
CREATE INDEX idx_model_evaluations_run_id ON model_evaluations(model_run_id);
CREATE INDEX idx_predictions_model_run ON predictions(model_run_id);
CREATE INDEX idx_predictions_record ON predictions(record_id);
CREATE INDEX idx_explainability_prediction_id ON explainability_results(prediction_id);

-- Pipeline & Insights Indexes
CREATE INDEX idx_pipeline_stages_run_order ON pipeline_stages(pipeline_run_id, stage_order);
CREATE INDEX idx_insights_project_id ON insights(project_id);

-- JSONB GIN Indexes for deep metadata searches
CREATE INDEX idx_features_metadata_gin ON features USING GIN(metadata);
CREATE INDEX idx_model_runs_hyperparams_gin ON model_runs USING GIN(hyperparameters);
CREATE INDEX idx_explainability_modality_gin ON explainability_results USING GIN(modality_importance);
CREATE INDEX idx_quality_reports_metrics_gin ON data_quality_reports USING GIN(detailed_metrics);
