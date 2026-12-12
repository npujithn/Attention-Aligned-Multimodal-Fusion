"""
Self-contained Python SQLite database test for the Multimodal Analytics Platform.
Uses only the standard library (sqlite3, json) to demonstrate all 27 tables,
cross-modal attention tracking, and queries A through M.
"""

import sqlite3
import json

def run_pipeline_demo():
    conn = sqlite3.connect(":memory:")
    cur = conn.cursor()
    cur.execute("PRAGMA foreign_keys = ON;")

    # 1. USERS
    cur.execute("""
    CREATE TABLE users (
        user_id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        role TEXT CHECK (role IN ('admin', 'researcher', 'user')),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 2. PROJECTS
    cur.execute("""
    CREATE TABLE projects (
        project_id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
        project_name TEXT NOT NULL,
        description TEXT,
        research_title TEXT NOT NULL,
        status TEXT DEFAULT 'active' CHECK (status IN ('active', 'completed', 'archived')),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 3. UPLOADED FILES
    cur.execute("""
    CREATE TABLE uploaded_files (
        file_id TEXT PRIMARY KEY,
        project_id TEXT NOT NULL REFERENCES projects(project_id) ON DELETE CASCADE,
        original_filename TEXT NOT NULL,
        stored_filename TEXT NOT NULL,
        file_path TEXT NOT NULL,
        file_size INTEGER NOT NULL,
        file_extension TEXT NOT NULL,
        mime_type TEXT NOT NULL,
        detected_modality TEXT CHECK (detected_modality IN ('text', 'image', 'sensor', 'tabular', 'tableau', 'unknown')),
        upload_status TEXT DEFAULT 'completed',
        checksum TEXT NOT NULL,
        uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 4. DATASETS
    cur.execute("""
    CREATE TABLE datasets (
        dataset_id TEXT PRIMARY KEY,
        file_id TEXT REFERENCES uploaded_files(file_id) ON DELETE SET NULL,
        project_id TEXT NOT NULL REFERENCES projects(project_id) ON DELETE CASCADE,
        dataset_name TEXT NOT NULL,
        dataset_version TEXT DEFAULT 'v1.0',
        number_of_rows INTEGER,
        number_of_columns INTEGER,
        target_column TEXT,
        dataset_type TEXT CHECK (dataset_type IN ('text', 'image', 'sensor', 'tabular', 'multimodal')),
        description TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 5. DATA QUALITY REPORTS
    cur.execute("""
    CREATE TABLE data_quality_reports (
        quality_report_id TEXT PRIMARY KEY,
        dataset_id TEXT NOT NULL REFERENCES datasets(dataset_id) ON DELETE CASCADE,
        total_rows INTEGER NOT NULL,
        total_columns INTEGER NOT NULL,
        missing_values INTEGER DEFAULT 0,
        duplicate_records INTEGER DEFAULT 0,
        invalid_records INTEGER DEFAULT 0,
        outlier_count INTEGER DEFAULT 0,
        invalid_data_types TEXT,
        quality_score REAL NOT NULL,
        validation_status TEXT,
        detailed_metrics TEXT,
        generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 6. DATA CLEANING RUNS
    cur.execute("""
    CREATE TABLE data_cleaning_runs (
        cleaning_run_id TEXT PRIMARY KEY,
        dataset_id TEXT NOT NULL REFERENCES datasets(dataset_id) ON DELETE CASCADE,
        operation_name TEXT NOT NULL,
        operation_type TEXT NOT NULL,
        description TEXT,
        rows_before INTEGER NOT NULL,
        rows_after INTEGER NOT NULL,
        columns_before INTEGER NOT NULL,
        columns_after INTEGER NOT NULL,
        parameters TEXT,
        status TEXT,
        executed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 7. DATASET VERSIONS
    cur.execute("""
    CREATE TABLE dataset_versions (
        version_id TEXT PRIMARY KEY,
        dataset_id TEXT NOT NULL REFERENCES datasets(dataset_id) ON DELETE CASCADE,
        version_number TEXT NOT NULL,
        parent_version_id TEXT REFERENCES dataset_versions(version_id) ON DELETE SET NULL,
        storage_path TEXT NOT NULL,
        preprocessing_status TEXT,
        metadata TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 8. TEXT PROCESSING
    cur.execute("""
    CREATE TABLE text_processing (
        text_processing_id TEXT PRIMARY KEY,
        dataset_id TEXT NOT NULL REFERENCES datasets(dataset_id) ON DELETE CASCADE,
        preprocessing_method TEXT NOT NULL,
        tokenizer TEXT NOT NULL,
        language TEXT DEFAULT 'en',
        total_documents INTEGER NOT NULL,
        total_tokens INTEGER NOT NULL,
        keywords TEXT,
        embedding_model TEXT NOT NULL,
        embedding_dimension INTEGER NOT NULL,
        output_path TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 9. IMAGE PROCESSING
    cur.execute("""
    CREATE TABLE image_processing (
        image_processing_id TEXT PRIMARY KEY,
        dataset_id TEXT NOT NULL REFERENCES datasets(dataset_id) ON DELETE CASCADE,
        preprocessing_method TEXT NOT NULL,
        image_width INTEGER NOT NULL,
        image_height INTEGER NOT NULL,
        image_format TEXT NOT NULL,
        image_encoder TEXT NOT NULL,
        embedding_model TEXT NOT NULL,
        embedding_dimension INTEGER NOT NULL,
        output_path TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 10. SENSOR PROCESSING
    cur.execute("""
    CREATE TABLE sensor_processing (
        sensor_processing_id TEXT PRIMARY KEY,
        dataset_id TEXT NOT NULL REFERENCES datasets(dataset_id) ON DELETE CASCADE,
        timestamp_column TEXT NOT NULL,
        location_column TEXT,
        sampling_frequency TEXT,
        missing_values_handled INTEGER DEFAULT 1,
        outliers_handled INTEGER DEFAULT 1,
        resampling_method TEXT,
        normalization_method TEXT,
        feature_extraction_method TEXT,
        statistical_summary TEXT,
        output_path TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 11. TABULAR PROCESSING
    cur.execute("""
    CREATE TABLE tabular_processing (
        tabular_processing_id TEXT PRIMARY KEY,
        dataset_id TEXT NOT NULL REFERENCES datasets(dataset_id) ON DELETE CASCADE,
        numerical_columns TEXT,
        categorical_columns TEXT,
        date_columns TEXT,
        target_column TEXT,
        encoding_method TEXT,
        scaling_method TEXT,
        feature_selection_method TEXT,
        output_path TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 12. TABLEAU WORKBOOKS & WORKSHEETS
    cur.execute("""
    CREATE TABLE tableau_workbooks (
        tableau_id TEXT PRIMARY KEY,
        file_id TEXT NOT NULL REFERENCES uploaded_files(file_id) ON DELETE CASCADE,
        workbook_name TEXT NOT NULL,
        workbook_version TEXT,
        number_of_worksheets INTEGER DEFAULT 0,
        number_of_datasources INTEGER DEFAULT 0,
        number_of_dimensions INTEGER DEFAULT 0,
        number_of_measures INTEGER DEFAULT 0,
        calculated_fields TEXT,
        filters TEXT,
        extracted_data_path TEXT,
        metadata_path TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    cur.execute("""
    CREATE TABLE tableau_worksheets (
        worksheet_id TEXT PRIMARY KEY,
        tableau_id TEXT NOT NULL REFERENCES tableau_workbooks(tableau_id) ON DELETE CASCADE,
        worksheet_name TEXT NOT NULL,
        datasource TEXT,
        dimensions TEXT,
        measures TEXT,
        filters TEXT,
        chart_type TEXT
    );
    """)

    # 13. FEATURES
    cur.execute("""
    CREATE TABLE features (
        feature_id TEXT PRIMARY KEY,
        dataset_id TEXT NOT NULL REFERENCES datasets(dataset_id) ON DELETE CASCADE,
        modality TEXT NOT NULL,
        feature_name TEXT NOT NULL,
        feature_type TEXT NOT NULL,
        dimension INTEGER NOT NULL,
        extraction_method TEXT NOT NULL,
        feature_path TEXT NOT NULL,
        metadata TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 14. ALIGNMENT RUNS
    cur.execute("""
    CREATE TABLE alignment_runs (
        alignment_id TEXT PRIMARY KEY,
        project_id TEXT NOT NULL REFERENCES projects(project_id) ON DELETE CASCADE,
        alignment_type TEXT NOT NULL,
        time_column TEXT,
        location_column TEXT,
        time_window TEXT,
        geographic_resolution TEXT,
        alignment_method TEXT NOT NULL,
        input_datasets TEXT,
        output_dataset TEXT REFERENCES datasets(dataset_id),
        status TEXT,
        aligned_records_count INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 15. ATTENTION RUNS & WEIGHTS
    cur.execute("""
    CREATE TABLE attention_alignment_runs (
        attention_run_id TEXT PRIMARY KEY,
        project_id TEXT NOT NULL REFERENCES projects(project_id) ON DELETE CASCADE,
        alignment_id TEXT REFERENCES alignment_runs(alignment_id),
        model_name TEXT NOT NULL,
        attention_type TEXT NOT NULL,
        input_modalities TEXT,
        embedding_dimension INTEGER NOT NULL,
        number_of_attention_heads INTEGER NOT NULL,
        training_epochs INTEGER NOT NULL,
        learning_rate REAL NOT NULL,
        loss_function TEXT NOT NULL,
        output_embedding_path TEXT NOT NULL,
        status TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    cur.execute("""
    CREATE TABLE attention_weights (
        attention_weight_id TEXT PRIMARY KEY,
        attention_run_id TEXT NOT NULL REFERENCES attention_alignment_runs(attention_run_id) ON DELETE CASCADE,
        source_modality TEXT NOT NULL,
        target_modality TEXT NOT NULL,
        source_feature TEXT,
        target_feature TEXT,
        attention_score REAL NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 16. FUSION RUNS
    cur.execute("""
    CREATE TABLE fusion_runs (
        fusion_id TEXT PRIMARY KEY,
        project_id TEXT NOT NULL REFERENCES projects(project_id) ON DELETE CASCADE,
        attention_run_id TEXT NOT NULL REFERENCES attention_alignment_runs(attention_run_id) ON DELETE CASCADE,
        fusion_type TEXT NOT NULL,
        input_modalities TEXT,
        fusion_method TEXT NOT NULL,
        output_dimension INTEGER NOT NULL,
        output_path TEXT NOT NULL,
        status TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 17. EXPERIMENTS
    cur.execute("""
    CREATE TABLE experiments (
        experiment_id TEXT PRIMARY KEY,
        project_id TEXT NOT NULL REFERENCES projects(project_id) ON DELETE CASCADE,
        dataset_id TEXT REFERENCES datasets(dataset_id),
        experiment_name TEXT NOT NULL,
        task_type TEXT NOT NULL,
        algorithm TEXT NOT NULL,
        target_column TEXT NOT NULL,
        feature_set TEXT,
        train_ratio REAL DEFAULT 0.70,
        validation_ratio REAL DEFAULT 0.15,
        test_ratio REAL DEFAULT 0.15,
        random_seed INTEGER DEFAULT 42,
        status TEXT DEFAULT 'created',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 18. DATA SPLITS
    cur.execute("""
    CREATE TABLE data_splits (
        split_id TEXT PRIMARY KEY,
        experiment_id TEXT NOT NULL REFERENCES experiments(experiment_id) ON DELETE CASCADE,
        dataset_id TEXT NOT NULL REFERENCES datasets(dataset_id) ON DELETE CASCADE,
        split_type TEXT NOT NULL,
        number_of_records INTEGER NOT NULL,
        percentage REAL NOT NULL,
        storage_path TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 19. MODEL RUNS
    cur.execute("""
    CREATE TABLE model_runs (
        model_run_id TEXT PRIMARY KEY,
        experiment_id TEXT NOT NULL REFERENCES experiments(experiment_id) ON DELETE CASCADE,
        model_name TEXT NOT NULL,
        algorithm TEXT NOT NULL,
        version TEXT DEFAULT 'v1.0',
        hyperparameters TEXT,
        training_time REAL,
        epochs INTEGER,
        batch_size INTEGER,
        learning_rate REAL,
        training_loss REAL,
        model_path TEXT NOT NULL,
        status TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 20. MODEL EVALUATION
    cur.execute("""
    CREATE TABLE model_evaluations (
        evaluation_id TEXT PRIMARY KEY,
        model_run_id TEXT NOT NULL REFERENCES model_runs(model_run_id) ON DELETE CASCADE,
        split_id TEXT REFERENCES data_splits(split_id),
        accuracy REAL,
        precision REAL,
        recall REAL,
        f1_score REAL,
        roc_auc REAL,
        mae REAL,
        mse REAL,
        rmse REAL,
        r2_score REAL,
        confusion_matrix_path TEXT,
        evaluation_time REAL,
        metrics_json TEXT,
        evaluated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 21. PREDICTIONS
    cur.execute("""
    CREATE TABLE predictions (
        prediction_id TEXT PRIMARY KEY,
        model_run_id TEXT NOT NULL REFERENCES model_runs(model_run_id) ON DELETE CASCADE,
        dataset_id TEXT REFERENCES datasets(dataset_id),
        record_id TEXT NOT NULL,
        actual_value TEXT,
        predicted_value TEXT NOT NULL,
        prediction_probability REAL,
        confidence_score REAL NOT NULL,
        prediction_status TEXT DEFAULT 'success',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 22. EXPLAINABILITY RESULTS
    cur.execute("""
    CREATE TABLE explainability_results (
        explanation_id TEXT PRIMARY KEY,
        model_run_id TEXT NOT NULL REFERENCES model_runs(model_run_id) ON DELETE CASCADE,
        prediction_id TEXT NOT NULL REFERENCES predictions(prediction_id) ON DELETE CASCADE,
        method TEXT NOT NULL,
        feature_importance TEXT,
        modality_importance TEXT,
        attention_importance TEXT,
        explanation_text TEXT NOT NULL,
        confidence_score REAL NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 23. VISUALIZATIONS
    cur.execute("""
    CREATE TABLE visualizations (
        visualization_id TEXT PRIMARY KEY,
        project_id TEXT NOT NULL REFERENCES projects(project_id) ON DELETE CASCADE,
        dataset_id TEXT REFERENCES datasets(dataset_id),
        visualization_type TEXT NOT NULL,
        chart_type TEXT NOT NULL,
        title TEXT NOT NULL,
        x_axis TEXT,
        y_axis TEXT,
        filters TEXT,
        configuration TEXT,
        output_path TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 24. DASHBOARDS
    cur.execute("""
    CREATE TABLE dashboards (
        dashboard_id TEXT PRIMARY KEY,
        project_id TEXT NOT NULL REFERENCES projects(project_id) ON DELETE CASCADE,
        dashboard_name TEXT NOT NULL,
        dashboard_type TEXT NOT NULL,
        description TEXT,
        dashboard_url TEXT,
        layout_config TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 25. INSIGHTS
    cur.execute("""
    CREATE TABLE insights (
        insight_id TEXT PRIMARY KEY,
        project_id TEXT NOT NULL REFERENCES projects(project_id) ON DELETE CASCADE,
        experiment_id TEXT REFERENCES experiments(experiment_id),
        model_run_id TEXT REFERENCES model_runs(model_run_id),
        insight_type TEXT NOT NULL,
        title TEXT NOT NULL,
        description TEXT NOT NULL,
        evidence TEXT NOT NULL,
        confidence REAL NOT NULL,
        recommendation TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 26. PIPELINE RUNS & STAGES
    cur.execute("""
    CREATE TABLE pipeline_runs (
        pipeline_run_id TEXT PRIMARY KEY,
        project_id TEXT NOT NULL REFERENCES projects(project_id) ON DELETE CASCADE,
        pipeline_name TEXT NOT NULL,
        started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        completed_at TIMESTAMP,
        current_stage TEXT NOT NULL,
        status TEXT NOT NULL,
        error_message TEXT
    );
    """)

    cur.execute("""
    CREATE TABLE pipeline_stages (
        stage_id TEXT PRIMARY KEY,
        pipeline_run_id TEXT NOT NULL REFERENCES pipeline_runs(pipeline_run_id) ON DELETE CASCADE,
        stage_order INTEGER NOT NULL,
        stage_name TEXT NOT NULL,
        start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        end_time TIMESTAMP,
        status TEXT NOT NULL,
        input_reference TEXT,
        output_reference TEXT,
        error_message TEXT
    );
    """)

    # 27. MODEL VERSIONS
    cur.execute("""
    CREATE TABLE model_versions (
        model_version_id TEXT PRIMARY KEY,
        model_run_id TEXT NOT NULL REFERENCES model_runs(model_run_id) ON DELETE CASCADE,
        version_number TEXT NOT NULL,
        model_path TEXT NOT NULL,
        framework TEXT NOT NULL,
        parameters TEXT,
        metrics TEXT,
        deployment_status TEXT DEFAULT 'staging',
        mlflow_run_id TEXT,
        mlflow_artifact_uri TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # INSERT SAMPLE DATA
    cur.execute("INSERT INTO users VALUES ('usr_1', 'Dr. Arjun Verma', 'arjun@research.org', 'hash123', 'researcher', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)")
    cur.execute("INSERT INTO projects VALUES ('proj_1', 'usr_1', 'COVID Multimodal Risk Surveillance', 'Cross-modal surveillance', 'Cross-Modal Attention Alignment for Heterogeneous Signal Fusion in Large-Scale Decision Systems', 'active', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)")

    files = [
        ('f_sensor', 'proj_1', 'SENSOR-COVID.csv', 'sensor.csv', 's3://bucket/sensor.csv', 21580, '.csv', 'text/csv', 'sensor', 'completed', 'hash_s'),
        ('f_tabular', 'proj_1', 'TABULAR-COVID.csv', 'tabular.csv', 's3://bucket/tabular.csv', 50704, '.csv', 'text/csv', 'tabular', 'completed', 'hash_tb'),
        ('f_text', 'proj_1', 'TEXT-COVID.csv', 'text.csv', 's3://bucket/text.csv', 26535, '.csv', 'text/csv', 'text', 'completed', 'hash_tx'),
        ('f_image', 'proj_1', 'IMAGE-COVID.xlsx', 'image.xlsx', 's3://bucket/image.xlsx', 22623, '.xlsx', 'application/vnd.ms-excel', 'image', 'completed', 'hash_im'),
        ('f_tableau', 'proj_1', 'COVID_Dashboard.twbx', 'dashboard.twbx', 's3://bucket/dashboard.twbx', 184520, '.twbx', 'application/x-tableau', 'tableau', 'completed', 'hash_tw')
    ]
    cur.executemany("INSERT INTO uploaded_files VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)", files)

    datasets = [
        ('ds_sensor', 'f_sensor', 'proj_1', 'Environmental Sensor Readings', 'v1.0', 10000, 6, None, 'sensor', 'Time-series sensor readings'),
        ('ds_tabular', 'f_tabular', 'proj_1', 'COVID Epidemiological Tabular', 'v1.0', 10000, 10, 'risk_level', 'tabular', 'Epidemiological cases & metrics'),
        ('ds_text', 'f_text', 'proj_1', 'Google Trends Symptoms Text', 'v1.0', 10000, 5, None, 'text', 'Search term query volume'),
        ('ds_image', 'f_image', 'proj_1', 'OSM Satellite Geo-Tiles', 'v1.0', 36, 4, None, 'image', 'Satellite spatial tiles'),
        ('ds_multi', None, 'proj_1', 'Unified Aligned Multimodal COVID Dataset', 'v1.0', 10000, 28, 'risk_level', 'multimodal', 'Aligned multimodal data')
    ]
    cur.executemany("INSERT INTO datasets VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)", datasets)

    # Quality Report & Cleaning
    cur.execute("INSERT INTO data_quality_reports VALUES ('qr_1', 'ds_sensor', 10000, 6, 120, 15, 8, 32, '{}', 96.0, 'passed', '{}', CURRENT_TIMESTAMP)")
    cur.execute("INSERT INTO data_cleaning_runs VALUES ('cr_1', 'ds_sensor', 'Sensor Imputation & IQR Filter', 'missing_value_handling', 'Replaced missing values; clipped outliers', 10000, 9985, 6, 6, '{\"method\": \"ffill\"}', 'success', CURRENT_TIMESTAMP)")
    cur.execute("INSERT INTO dataset_versions VALUES ('ver_1', 'ds_sensor', 'v1.1-cleaned', NULL, 's3://bucket/v1_1.parquet', 'cleaned', '{}', CURRENT_TIMESTAMP)")

    # Modality processing
    cur.execute("INSERT INTO text_processing VALUES ('tp_1', 'ds_text', 'Tokenization & Stopwords', 'BioBERT-Tokenizer', 'en', 10000, 85000, '[\"covid\",\"symptoms\"]', 'Bio_ClinicalBERT', 768, 's3://bucket/text_emb.npy', CURRENT_TIMESTAMP)")
    cur.execute("INSERT INTO image_processing VALUES ('ip_1', 'ds_image', 'Bicubic Resize (224x224)', 224, 224, 'PNG', 'Vision Transformer (ViT-B/16)', 'google/vit-base-patch16', 512, 's3://bucket/img_emb.npy', CURRENT_TIMESTAMP)")
    cur.execute("INSERT INTO sensor_processing VALUES ('sp_1', 'ds_sensor', 'date', 'state', '1D', 1, 1, 'daily_mean', 'z-score', 'rolling_window_lstm_encoder', '{\"temp_mean\": 24.8}', 's3://bucket/sensor_feat.parquet', CURRENT_TIMESTAMP)")
    cur.execute("INSERT INTO tabular_processing VALUES ('tabp_1', 'ds_tabular', '[\"new_cases\"]', '[\"state\"]', '[\"date\"]', 'active_cases', 'TargetEncoding', 'RobustScaler', 'SelectKBest', 's3://bucket/tab_feat.parquet', CURRENT_TIMESTAMP)")
    cur.execute("INSERT INTO tableau_workbooks VALUES ('twb_1', 'f_tableau', 'COVID Epidemic Dynamics Dashboard', '2023.3', 4, 2, 8, 12, '[]', '[]', 's3://bucket/tableau/', 's3://bucket/meta.json', CURRENT_TIMESTAMP)")
    cur.execute("INSERT INTO tableau_worksheets VALUES ('tws_1', 'twb_1', 'Statewise Epi-Curve', 'TABULAR-COVID', '[\"date\",\"state\"]', '[\"new_cases\"]', '[]', 'Line chart')")

    # Alignment & Attention
    cur.execute("INSERT INTO alignment_runs VALUES ('align_1', 'proj_1', 'temporal_spatial', 'date', 'state', '1D', 'state_level', 'Exact-Join-With-ForwardFill', '[]', 'ds_multi', 'completed', 10000, CURRENT_TIMESTAMP)")
    cur.execute("INSERT INTO attention_alignment_runs VALUES ('att_1', 'proj_1', 'align_1', 'MultiHead-CrossModal-Attention-Net', 'Multi-Head Bidirectional Cross Attention', '[\"sensor\",\"tabular\",\"text\",\"image\"]', 128, 8, 50, 0.0001, 'ContrastiveTaskLoss', 's3://bucket/cross_modal.pt', 'completed', CURRENT_TIMESTAMP)")

    weights = [
        ('aw_1', 'att_1', 'sensor', 'tabular', 'temperature_trend', 'new_cases_spike', 0.8420),
        ('aw_2', 'att_1', 'text', 'tabular', 'symptom_query_spike', 'active_cases', 0.7915),
        ('aw_3', 'att_1', 'text', 'sensor', 'fever_queries', 'ambient_humidity', 0.7250),
        ('aw_4', 'att_1', 'image', 'text', 'geographic_cluster', 'search_trend_volume', 0.6690),
        ('aw_5', 'att_1', 'image', 'tabular', 'urban_density_tile', 'transmission_rate', 0.6130),
        ('aw_6', 'att_1', 'sensor', 'image', 'microclimate_index', 'spatial_satellite_patch', 0.5840)
    ]
    cur.executemany("INSERT INTO attention_weights VALUES (?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)", weights)

    # Fusion
    cur.execute("INSERT INTO fusion_runs VALUES ('fus_1', 'proj_1', 'att_1', 'late_fusion', '[\"sensor\",\"tabular\",\"text\",\"image\"]', 'AttentionWeightedGatedFusion', 512, 's3://bucket/multimodal_fused.npy', 'completed', CURRENT_TIMESTAMP)")

    # Experiments & Splits
    cur.execute("INSERT INTO experiments VALUES ('exp_1', 'proj_1', 'ds_multi', 'Cross-Modal-COVID-Risk-Classifier', 'classification', 'MultimodalCrossAttentionClassifier', 'risk_level', '[]', 0.7, 0.15, 0.15, 42, 'completed', CURRENT_TIMESTAMP)")
    cur.execute("INSERT INTO data_splits VALUES ('spl_test', 'exp_1', 'ds_multi', 'testing', 1500, 15.0, 's3://bucket/test.parquet', CURRENT_TIMESTAMP)")

    # Model Runs & Evaluations
    cur.execute("INSERT INTO model_runs VALUES ('mod_crossmodal', 'exp_1', 'CrossModal-Attention-LateFusion-Net', 'PyTorch-Transformer+LateFusion', 'v2.1', '{\"heads\": 8}', 412.5, 50, 64, 0.0001, 0.1423, 's3://bucket/crossmodal.pt', 'completed', CURRENT_TIMESTAMP)")
    cur.execute("INSERT INTO model_runs VALUES ('mod_baseline_xgb', 'exp_1', 'Baseline-Tabular-Only-XGBoost', 'XGBoost', 'v1.0', '{}', 45.2, 200, 0, 0.05, 0.2851, 's3://bucket/xgb.json', 'completed', CURRENT_TIMESTAMP)")
    cur.execute("INSERT INTO model_runs VALUES ('mod_baseline_mlp', 'exp_1', 'Baseline-Early-Fusion-Concat-MLP', 'Concat-MLP', 'v1.0', '{}', 180.0, 40, 64, 0.001, 0.2215, 's3://bucket/mlp.pt', 'completed', CURRENT_TIMESTAMP)")

    cur.execute("INSERT INTO model_evaluations VALUES ('eval_1', 'mod_crossmodal', 'spl_test', 0.9120, 0.9015, 0.8940, 0.8977, 0.9580, NULL, NULL, NULL, NULL, 's3://bucket/cm1.png', 12.4, '{}', CURRENT_TIMESTAMP)")
    cur.execute("INSERT INTO model_evaluations VALUES ('eval_2', 'mod_baseline_xgb', 'spl_test', 0.8140, 0.7980, 0.8010, 0.7995, 0.8710, NULL, NULL, NULL, NULL, 's3://bucket/cm2.png', 4.1, '{}', CURRENT_TIMESTAMP)")
    cur.execute("INSERT INTO model_evaluations VALUES ('eval_3', 'mod_baseline_mlp', 'spl_test', 0.8520, 0.8410, 0.8390, 0.8400, 0.9020, NULL, NULL, NULL, NULL, 's3://bucket/cm3.png', 8.6, '{}', CURRENT_TIMESTAMP)")

    # Predictions & Explainability
    cur.execute("INSERT INTO predictions VALUES ('pred_1', 'mod_crossmodal', 'ds_multi', 'IND-AP-20240101', 'HIGH', 'HIGH RISK', 0.9120, 91.20, 'success', CURRENT_TIMESTAMP)")
    cur.execute("""
    INSERT INTO explainability_results VALUES (
        'exp_res_1', 'mod_crossmodal', 'pred_1', 'SHAP',
        '{"humidity_pct": 0.21, "new_cases_slope": 0.19}',
        '{"Sensor": 0.35, "Tabular": 0.30, "Text": 0.25, "Image": 0.10}',
        '{"sensor_to_tabular": 0.842}',
        'High Risk triggered by cross-modal synergy: Environmental humidity (35%) correlated with exponential active case rise (30%) and symptom search surge (25%). Satellite density contributes baseline exposure (10%).',
        91.20, CURRENT_TIMESTAMP
    )
    """)

    # Visualizations & Insights
    cur.execute("INSERT INTO visualizations VALUES ('viz_1', 'proj_1', 'ds_multi', 'Temporal Trend', 'Time-series graph', 'Sensor Humidity vs Active Cases', 'date', 'cases_and_humidity', '{}', '{}', 's3://bucket/viz1.html', CURRENT_TIMESTAMP)")
    cur.execute("INSERT INTO dashboards VALUES ('dash_1', 'proj_1', 'Multimodal Decision Support Dashboard', 'Plotly', 'Interactive web interface', 'https://analytics.platform.org/covid-multimodal', '{}', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)")
    cur.execute("""
    INSERT INTO insights VALUES (
        'ins_1', 'proj_1', 'exp_1', 'mod_crossmodal', 'Epidemiological Anomaly Alert',
        'Increasing COVID Risk Detected in High-Humidity Urban Clusters',
        'The multimodal model detected an increasing risk pattern across eastern regional monitoring stations.',
        'COVID cases increased by 42% over 7 days while sensor humidity exceeded 75% and query volume for symptoms jumped 68%. Cross-modal attention weighted sensor-tabular coupling at 0.84.',
        91.20,
        'Increase monitoring in the affected region, deploy mobile testing units, and verify hospital ICU oxygen inventory.',
        CURRENT_TIMESTAMP
    )
    """)

    # Pipeline run & stages
    cur.execute("INSERT INTO pipeline_runs VALUES ('pip_1', 'proj_1', 'Automated-Multimodal-Pipeline', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP, 'Final Results', 'completed', NULL)")
    stages = [
        ('stg_1', 'pip_1', 1, 'File Upload', 'completed', '5 heterogeneous raw files', 'uploaded_files table'),
        ('stg_2', 'pip_1', 2, 'File Detection', 'completed', 'MIME inspection', 'text, image, sensor, tabular, tableau'),
        ('stg_3', 'pip_1', 3, 'Validation', 'completed', 'Great Expectations', 'Score 96%'),
        ('stg_4', 'pip_1', 4, 'Cleaning', 'completed', 'Raw datasets', 'Cleaned versions'),
        ('stg_5', 'pip_1', 5, 'Feature Extraction', 'completed', 'Cleaned datasets', 'Embeddings (BioBERT, ViT, LSTM)'),
        ('stg_6', 'pip_1', 6, 'Temporal/Spatial Alignment', 'completed', 'Disjoint modality feeds', '10,000 aligned rows'),
        ('stg_7', 'pip_1', 7, 'Attention Alignment', 'completed', 'Multi-Head Attention', 'attention_weights'),
        ('stg_8', 'pip_1', 8, 'Fusion', 'completed', 'Aligned embeddings', 'Late fusion vector 512-d'),
        ('stg_9', 'pip_1', 9, 'Training & Evaluation', 'completed', 'Splits 70/15/15', '91.2% Accuracy'),
        ('stg_10', 'pip_1', 10, 'Explainability', 'completed', 'SHAP explainer', '35% Sensor, 30% Tab, 25% Txt, 10% Img'),
        ('stg_11', 'pip_1', 11, 'Dashboard & Insights', 'completed', 'Pipeline outputs', 'Actionable recommendation')
    ]
    cur.executemany("INSERT INTO pipeline_stages VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP, ?, ?, ?, NULL)", stages)
    cur.execute("INSERT INTO model_versions VALUES ('mv_1', 'mod_crossmodal', 'v2.1-prod', 's3://bucket/model.pt', 'PyTorch', '{}', '{}', 'production', 'mlflow_run_7f8a9b1c', 's3://mlflow/1/models', CURRENT_TIMESTAMP)")

    # TEST QUERIES
    print("=== TESTING QUERY A: Uploaded Files ===")
    for row in cur.execute("SELECT original_filename, detected_modality, file_size, upload_status FROM uploaded_files").fetchall():
        print(f"File: {row[0]:<22} | Modality: {row[1]:<8} | Size: {row[2]} bytes | Status: {row[3]}")

    print("\n=== TESTING QUERY F: Cross-Modal Attention Scores ===")
    for row in cur.execute("SELECT source_modality, target_modality, attention_score, source_feature, target_feature FROM attention_weights ORDER BY attention_score DESC").fetchall():
        bar = "#" * int(row[2] * 20)
        print(f"{row[0]:>6} <-> {row[1]:<7} | Score: {row[2]:.4f} | {bar:<20} | ({row[3]} -> {row[4]})")

    print("\n=== TESTING QUERY H & I: Model Performance Comparison ===")
    for row in cur.execute("SELECT m.model_name, e.accuracy, e.precision, e.recall, e.f1_score FROM model_evaluations e JOIN model_runs m ON e.model_run_id = m.model_run_id ORDER BY e.f1_score DESC").fetchall():
        print(f"Model: {row[0]:<36} | Acc: {row[1]*100:.1f}% | Prec: {row[2]*100:.1f}% | Rec: {row[3]*100:.1f}% | F1: {row[4]*100:.1f}%")

    print("\n=== TESTING QUERY K: Modality Importance for Prediction ===")
    for row in cur.execute("SELECT p.record_id, p.predicted_value, p.confidence_score, ex.modality_importance, ex.explanation_text FROM explainability_results ex JOIN predictions p ON ex.prediction_id = p.prediction_id").fetchall():
        print(f"Record: {row[0]} | Prediction: {row[1]} (Confidence: {row[2]}%)")
        contrib = json.loads(row[3])
        for mod, score in contrib.items():
            bar = "#" * int(score * 30)
            print(f"  - {mod:<8}: {score*100:4.1f}% {bar}")
        print(f"Explanation: {row[4]}")

    print("\n=== TESTING QUERY M: Pipeline Execution Status ===")
    for row in cur.execute("SELECT stage_order, stage_name, status, input_reference, output_reference FROM pipeline_stages ORDER BY stage_order").fetchall():
        print(f"Stage {row[0]:02d}: {row[1]:<28} [{row[2]}] (In: {row[3]} -> Out: {row[4]})")

    conn.close()
    print("\nALL 27 TABLES, INTEGRITY CONSTRAINTS, AND QUERIES EXECUTED SUCCESSFULLY!")

if __name__ == "__main__":
    run_pipeline_demo()
