-- =============================================================================
-- SYSTEM: Cross-Modal Attention Alignment for Heterogeneous Signal Fusion
-- PURPOSE: End-to-End Seed Data (Realistic COVID Multimodal Pipeline Data)
-- =============================================================================

-- Deterministic UUIDs for coherent relational links across tables
DO $$
DECLARE
    -- User & Project
    v_user_id UUID := 'a0000000-0000-0000-0000-000000000001';
    v_project_id UUID := 'b0000000-0000-0000-0000-000000000001';

    -- Uploaded Files
    v_file_sensor UUID := 'c0000000-0000-0000-0000-000000000001';
    v_file_tabular UUID := 'c0000000-0000-0000-0000-000000000002';
    v_file_text UUID := 'c0000000-0000-0000-0000-000000000003';
    v_file_image UUID := 'c0000000-0000-0000-0000-000000000004';
    v_file_tableau UUID := 'c0000000-0000-0000-0000-000000000005';

    -- Datasets
    v_ds_sensor UUID := 'd0000000-0000-0000-0000-000000000001';
    v_ds_tabular UUID := 'd0000000-0000-0000-0000-000000000002';
    v_ds_text UUID := 'd0000000-0000-0000-0000-000000000003';
    v_ds_image UUID := 'd0000000-0000-0000-0000-000000000004';
    v_ds_multimodal UUID := 'd0000000-0000-0000-0000-000000000005';

    -- Dataset Versions
    v_ver_raw UUID := 'e0000000-0000-0000-0000-000000000001';
    v_ver_clean UUID := 'e0000000-0000-0000-0000-000000000002';
    v_ver_aligned UUID := 'e0000000-0000-0000-0000-000000000003';

    -- Processing & Tableau
    v_tableau_wb UUID := 'f0000000-0000-0000-0000-000000000001';
    v_alignment_run UUID := '11111111-0000-0000-0000-000000000001';
    v_attention_run UUID := '22222222-0000-0000-0000-000000000001';
    v_fusion_run UUID := '33333333-0000-0000-0000-000000000001';

    -- Experiment & Modeling
    v_experiment_id UUID := '44444444-0000-0000-0000-000000000001';
    v_split_train UUID := '55555555-0000-0000-0000-000000000001';
    v_split_val UUID := '55555555-0000-0000-0000-000000000002';
    v_split_test UUID := '55555555-0000-0000-0000-000000000003';
    v_model_run_id UUID := '66666666-0000-0000-0000-000000000001';
    v_prediction_id UUID := '77777777-0000-0000-0000-000000000001';
    v_pipeline_run_id UUID := '88888888-0000-0000-0000-000000000001';

BEGIN

-- 1. USERS
INSERT INTO users (user_id, name, email, password_hash, role)
VALUES (v_user_id, 'Dr. Arjun Verma', 'arjun.verma@research.org', '$2b$12$e8YkYgD4iN/b...hash', 'researcher');

-- 2. PROJECTS
INSERT INTO projects (project_id, user_id, project_name, description, research_title, status)
VALUES (
    v_project_id, 
    v_user_id, 
    'COVID Multimodal Risk Surveillance', 
    'Comprehensive cross-modal surveillance combining epidemiological stats, sensor weather, search trends, and satellite mapping.',
    'Cross-Modal Attention Alignment for Heterogeneous Signal Fusion in Large-Scale Decision Systems',
    'active'
);

-- 3. UPLOADED FILES (The 5 uploaded heterogeneous modalities)
INSERT INTO uploaded_files (file_id, project_id, original_filename, stored_filename, file_path, file_size, file_extension, mime_type, detected_modality, upload_status, checksum)
VALUES 
(v_file_sensor, v_project_id, 'SENSOR-COVID.csv', 'sensor_covid_20240101.csv', 's3://multimodal-bucket/raw/sensor_covid.csv', 21580, '.csv', 'text/csv', 'sensor', 'completed', 'sha256:4a8b79f012...'),
(v_file_tabular, v_project_id, 'TABULAR-COVID.csv', 'tabular_covid_20240101.csv', 's3://multimodal-bucket/raw/tabular_covid.csv', 50704, '.csv', 'text/csv', 'tabular', 'completed', 'sha256:8c9d11a234...'),
(v_file_text, v_project_id, 'TEXT-COVID.csv', 'text_covid_20240101.csv', 's3://multimodal-bucket/raw/text_covid.csv', 26535, '.csv', 'text/csv', 'text', 'completed', 'sha256:1e2f33c456...'),
(v_file_image, v_project_id, 'IMAGE-COVID.xlsx', 'image_covid_osm_tiles.xlsx', 's3://multimodal-bucket/raw/image_covid.xlsx', 22623, '.xlsx', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', 'image', 'completed', 'sha256:3a7d99f567...'),
(v_file_tableau, v_project_id, 'COVID_Dashboard.twbx', 'covid_dashboard_v1.twbx', 's3://multimodal-bucket/raw/covid_dashboard.twbx', 184520, '.twbx', 'application/x-tableau-twbx', 'tableau', 'completed', 'sha256:9f8e7d6c5b...');

-- 4. DATASETS
INSERT INTO datasets (dataset_id, file_id, project_id, dataset_name, dataset_version, number_of_rows, number_of_columns, target_column, dataset_type, description)
VALUES 
(v_ds_sensor, v_file_sensor, v_project_id, 'Environmental Sensor Readings', 'v1.0', 10000, 6, NULL, 'sensor', 'Environmental time-series (temp, humidity, precipitation)'),
(v_ds_tabular, v_file_tabular, v_project_id, 'COVID Epidemiological Tabular', 'v1.0', 10000, 10, 'risk_level', 'tabular', 'OWID/MoHFW daily confirmed cases, deaths, active cases'),
(v_ds_text, v_file_text, v_project_id, 'Google Trends Symptoms Text', 'v1.0', 10000, 5, NULL, 'text', 'Search term query volume and interest scores for symptom queries'),
(v_ds_image, v_file_image, v_project_id, 'OSM Satellite Geo-Tiles', 'v1.0', 36, 4, NULL, 'image', 'Geographic imagery coordinates and spatial tile descriptors'),
(v_ds_multimodal, NULL, v_project_id, 'Unified Aligned Multimodal COVID Dataset', 'v1.0', 10000, 28, 'risk_level', 'multimodal', 'Temporal-spatial aligned unified dataset across all 4 signal streams');

-- 5. DATA QUALITY REPORTS
INSERT INTO data_quality_reports (dataset_id, total_rows, total_columns, missing_values, duplicate_records, invalid_records, outlier_count, invalid_data_types, quality_score, validation_status, detailed_metrics)
VALUES 
(v_ds_sensor, 10000, 6, 120, 15, 8, 32, '{"avg_temp_c": "none", "humidity_pct": "1 null string"}'::jsonb, 96.00, 'passed', '{"completeness": 0.988, "uniqueness": 0.998, "validity": 0.992}'::jsonb),
(v_ds_tabular, 10000, 10, 45, 0, 0, 12, '{}'::jsonb, 98.50, 'passed', '{"completeness": 0.995, "uniqueness": 1.000, "validity": 0.998}'::jsonb);

-- 6. DATA CLEANING RUNS
INSERT INTO data_cleaning_runs (dataset_id, operation_name, operation_type, description, rows_before, rows_after, columns_before, columns_after, parameters, status)
VALUES 
(v_ds_sensor, 'Sensor Imputation & IQR Outlier Filter', 'missing_value_handling', 'Replaced missing sensor values via forward-fill; clipped abnormal values (-999) using IQR.', 10000, 9985, 6, 6, '{"method": "forward_fill", "outlier_threshold": 3.0}'::jsonb, 'success'),
(v_ds_sensor, 'Deduplication', 'duplicate_removal', 'Removed duplicate timestamped state observations.', 9985, 9970, 6, 6, '{"subset": ["state", "date"]}'::jsonb, 'success');

-- 7. DATASET VERSIONS
INSERT INTO dataset_versions (version_id, dataset_id, version_number, parent_version_id, storage_path, preprocessing_status, metadata)
VALUES 
(v_ver_raw, v_ds_sensor, 'v1.0-raw', NULL, 's3://multimodal-bucket/versions/sensor_v1_0.parquet', 'raw', '{"stage": "raw_upload"}'::jsonb),
(v_ver_clean, v_ds_sensor, 'v1.1-cleaned', v_ver_raw, 's3://multimodal-bucket/versions/sensor_v1_1.parquet', 'cleaned', '{"cleaning_run": "IQR + ffill"}'::jsonb),
(v_ver_aligned, v_ds_multimodal, 'v1.2-aligned', NULL, 's3://multimodal-bucket/versions/multimodal_aligned_v1_2.parquet', 'aligned', '{"spatial_temporal_joined": true}'::jsonb);

-- 8. TEXT PROCESSING
INSERT INTO text_processing (dataset_id, preprocessing_method, tokenizer, language, total_documents, total_tokens, keywords, embedding_model, embedding_dimension, output_path)
VALUES (v_ds_text, 'Tokenization, Lowercasing, Stopword Removal', 'BioClinicalBERT-Tokenizer', 'en', 10000, 85000, '["covid", "symptoms", "fever", "cough", "hospital", "spike", "oxygen"]'::jsonb, 'emilyalsentzer/Bio_ClinicalBERT', 768, 's3://multimodal-bucket/embeddings/text_embeddings_768d.npy');

-- 9. IMAGE PROCESSING
INSERT INTO image_processing (dataset_id, preprocessing_method, image_width, image_height, image_format, image_encoder, embedding_model, embedding_dimension, output_path)
VALUES (v_ds_image, 'Bicubic Resize (224x224), ImageNet Normalization', 224, 224, 'PNG', 'Vision Transformer (ViT-B/16)', 'google/vit-base-patch16-224', 512, 's3://multimodal-bucket/embeddings/image_embeddings_512d.npy');

-- 10. SENSOR / TIME-SERIES PROCESSING
INSERT INTO sensor_processing (dataset_id, timestamp_column, location_column, sampling_frequency, missing_values_handled, outliers_handled, resampling_method, normalization_method, feature_extraction_method, statistical_summary, output_path)
VALUES (v_ds_sensor, 'date', 'state', '1D', TRUE, TRUE, 'daily_mean', 'z-score', 'rolling_window_lstm_encoder', '{"avg_temp_mean": 24.8, "humidity_mean": 68.2, "precip_sum": 312.4}'::jsonb, 's3://multimodal-bucket/features/sensor_features.parquet');

-- 11. TABULAR DATA PROCESSING
INSERT INTO tabular_processing (dataset_id, numerical_columns, categorical_columns, date_columns, target_column, encoding_method, scaling_method, feature_selection_method, output_path)
VALUES (v_ds_tabular, '["new_cases", "new_deaths", "total_cases", "total_deaths", "active_cases", "discharged"]'::jsonb, '["country", "state", "source"]'::jsonb, '["date"]'::jsonb, 'active_cases', 'TargetEncoding', 'RobustScaler', 'SelectKBest-MutualInfo', 's3://multimodal-bucket/features/tabular_processed.parquet');

-- 12. TABLEAU PROCESSING
INSERT INTO tableau_workbooks (tableau_id, file_id, workbook_name, workbook_version, number_of_worksheets, number_of_datasources, number_of_dimensions, number_of_measures, calculated_fields, filters, extracted_data_path, metadata_path)
VALUES (v_tableau_wb, v_file_tableau, 'COVID Epidemic Dynamics Dashboard', '2023.3', 4, 2, 8, 12, '["Case Growth Rate", "7-Day Moving Avg", "Mortality Ratio"]'::jsonb, '["Date Range", "State Selector"]'::jsonb, 's3://multimodal-bucket/tableau/extracted_data/', 's3://multimodal-bucket/tableau/metadata.json');

INSERT INTO tableau_worksheets (tableau_id, worksheet_name, datasource, dimensions, measures, filters, chart_type)
VALUES 
(v_tableau_wb, 'Statewise Epi-Curve', 'TABULAR-COVID', '["date", "state"]'::jsonb, '["new_cases", "7-Day Moving Avg"]'::jsonb, '["Date >= 2024-01-01"]'::jsonb, 'Line chart'),
(v_tableau_wb, 'Sensor vs Infection Heatmap', 'MULTIMODAL_FEDERATED', '["state", "temperature_bin"]'::jsonb, '["case_density"]'::jsonb, '[]'::jsonb, 'Heatmap');

-- 13. FEATURE MANAGEMENT
INSERT INTO features (dataset_id, modality, feature_name, feature_type, dimension, extraction_method, feature_path, metadata)
VALUES 
(v_ds_sensor, 'sensor', 'sensor_temporal_vector', 'sensor_feature', 128, 'Bidirectional-LSTM', 's3://multimodal-bucket/vectors/sensor_128d.pt', '{"window_size": 14}'::jsonb),
(v_ds_tabular, 'tabular', 'tabular_dense_projection', 'tabular_feature', 128, 'TabNet-Encoder', 's3://multimodal-bucket/vectors/tabular_128d.pt', '{"n_steps": 3}'::jsonb),
(v_ds_text, 'text', 'clinical_bert_query_vector', 'text_embedding', 128, 'BioClinicalBERT+LinearProjection', 's3://multimodal-bucket/vectors/text_128d.pt', '{"pooling": "mean"}'::jsonb),
(v_ds_image, 'image', 'satellite_spatial_vector', 'image_embedding', 128, 'ViT-B16+DenseHead', 's3://multimodal-bucket/vectors/image_128d.pt', '{"patch_size": 16}'::jsonb);

-- 14. TEMPORAL / SPATIAL ALIGNMENT
INSERT INTO alignment_runs (alignment_id, project_id, alignment_type, time_column, location_column, time_window, geographic_resolution, alignment_method, input_datasets, output_dataset, status, aligned_records_count)
VALUES (v_alignment_run, v_project_id, 'temporal_spatial', 'date', 'state', '1D', 'state_level', 'Exact-Join-With-ForwardFill', jsonb_build_array(v_ds_sensor, v_ds_tabular, v_ds_text, v_ds_image), v_ds_multimodal, 'completed', 10000);

-- 15. CROSS-MODAL ATTENTION ALIGNMENT (CORE RESEARCH NOVELTY)
INSERT INTO attention_alignment_runs (attention_run_id, project_id, alignment_id, model_name, attention_type, input_modalities, embedding_dimension, number_of_attention_heads, training_epochs, learning_rate, loss_function, output_embedding_path, status)
VALUES (v_attention_run, v_project_id, v_alignment_run, 'MultiHead-CrossModal-Attention-Net', 'Multi-Head Bidirectional Cross Attention', '["sensor", "tabular", "text", "image"]'::jsonb, 128, 8, 50, 0.000100, 'CrossModalContrastiveLoss + TaskCE', 's3://multimodal-bucket/embeddings/cross_modal_aligned.pt', 'completed');

-- Attention Weights (Cross-modal affinity matrix)
INSERT INTO attention_weights (attention_run_id, source_modality, target_modality, source_feature, target_feature, attention_score)
VALUES 
(v_attention_run, 'sensor', 'tabular', 'temperature_trend', 'new_cases_spike', 0.8420),
(v_attention_run, 'text', 'tabular', 'symptom_query_spike', 'active_cases', 0.7915),
(v_attention_run, 'image', 'tabular', 'urban_density_tile', 'transmission_rate', 0.6130),
(v_attention_run, 'text', 'sensor', 'fever_queries', 'ambient_humidity', 0.7250),
(v_attention_run, 'sensor', 'image', 'microclimate_index', 'spatial_satellite_patch', 0.5840),
(v_attention_run, 'image', 'text', 'geographic_cluster', 'search_trend_volume', 0.6690);

-- 16. MULTIMODAL FUSION
INSERT INTO fusion_runs (fusion_id, project_id, attention_run_id, fusion_type, input_modalities, fusion_method, output_dimension, output_path, status)
VALUES (v_fusion_run, v_project_id, v_attention_run, 'late_fusion', '["sensor", "tabular", "text", "image"]'::jsonb, 'AttentionWeightedGatedFusion', 512, 's3://multimodal-bucket/fused/unified_multimodal_vector_512d.npy', 'completed');

-- 17. EXPERIMENTS
INSERT INTO experiments (experiment_id, project_id, dataset_id, experiment_name, task_type, algorithm, target_column, feature_set, train_ratio, validation_ratio, test_ratio, random_seed, status)
VALUES (v_experiment_id, v_project_id, v_ds_multimodal, 'Cross-Modal-COVID-Risk-Classifier', 'classification', 'MultimodalCrossAttentionClassifier', 'risk_level', '["sensor_aligned", "tabular_aligned", "text_aligned", "image_aligned"]'::jsonb, 0.70, 0.15, 0.15, 42, 'completed');

-- 18. DATA SPLITS
INSERT INTO data_splits (split_id, experiment_id, dataset_id, split_type, number_of_records, percentage, storage_path)
VALUES 
(v_split_train, v_experiment_id, v_ds_multimodal, 'training', 7000, 70.00, 's3://multimodal-bucket/splits/train_7000.parquet'),
(v_split_val, v_experiment_id, v_ds_multimodal, 'validation', 1500, 15.00, 's3://multimodal-bucket/splits/val_1500.parquet'),
(v_split_test, v_experiment_id, v_ds_multimodal, 'testing', 1500, 15.00, 's3://multimodal-bucket/splits/test_1500.parquet');

-- 19. MODEL RUNS (Proposed Model vs Unimodal Baselines)
INSERT INTO model_runs (model_run_id, experiment_id, model_name, algorithm, version, hyperparameters, training_time, epochs, batch_size, learning_rate, training_loss, model_path, status)
VALUES 
(v_model_run_id, v_experiment_id, 'CrossModal-Attention-LateFusion-Net', 'PyTorch-Transformer+LateFusion', 'v2.1', '{"d_model": 128, "n_heads": 8, "dropout": 0.15, "fusion": "gated"}'::jsonb, 412.50, 50, 64, 0.000100, 0.142300, 's3://multimodal-bucket/models/crossmodal_attention_v2_1.pt', 'completed'),
('66666666-0000-0000-0000-000000000002', v_experiment_id, 'Baseline-Tabular-Only-XGBoost', 'XGBoost', 'v1.0', '{"max_depth": 6, "n_estimators": 200}'::jsonb, 45.20, 200, NULL, 0.050000, 0.285100, 's3://multimodal-bucket/models/xgboost_baseline.json', 'completed'),
('66666666-0000-0000-0000-000000000003', v_experiment_id, 'Baseline-Early-Fusion-Concat-MLP', 'Concat-MLP', 'v1.0', '{"hidden_dim": 256, "layers": 3}'::jsonb, 180.00, 40, 64, 0.001000, 0.221500, 's3://multimodal-bucket/models/concat_mlp.pt', 'completed');

-- 20. MODEL EVALUATIONS (Test Split Performance)
INSERT INTO model_evaluations (model_run_id, split_id, accuracy, precision, recall, f1_score, roc_auc, mae, mse, rmse, r2_score, confusion_matrix_path, evaluation_time, metrics_json)
VALUES 
(v_model_run_id, v_split_test, 0.9120, 0.9015, 0.8940, 0.8977, 0.9580, NULL, NULL, NULL, NULL, 's3://multimodal-bucket/eval/confusion_matrix_crossmodal.png', 12.40, '{"tp": 680, "fp": 72, "tn": 688, "fn": 60}'::jsonb),
('66666666-0000-0000-0000-000000000002', v_split_test, 0.8140, 0.7980, 0.8010, 0.7995, 0.8710, NULL, NULL, NULL, NULL, 's3://multimodal-bucket/eval/confusion_matrix_xgboost.png', 4.10, '{"tp": 600, "fp": 140, "tn": 621, "fn": 139}'::jsonb),
('66666666-0000-0000-0000-000000000003', v_split_test, 0.8520, 0.8410, 0.8390, 0.8400, 0.9020, NULL, NULL, NULL, NULL, 's3://multimodal-bucket/eval/confusion_matrix_concat.png', 8.60, '{"tp": 630, "fp": 112, "tn": 648, "fn": 110}'::jsonb);

-- 21. PREDICTIONS
INSERT INTO predictions (prediction_id, model_run_id, dataset_id, record_id, actual_value, predicted_value, prediction_probability, confidence_score, prediction_status)
VALUES 
(v_prediction_id, v_model_run_id, v_ds_multimodal, 'IND-AP-20240101', 'HIGH', 'HIGH RISK', 0.9120, 91.20, 'success');

-- 22. EXPLAINABILITY RESULTS (Exact attribution requested)
INSERT INTO explainability_results (explanation_id, model_run_id, prediction_id, method, feature_importance, modality_importance, attention_importance, explanation_text, confidence_score)
VALUES 
(
    '77777777-0000-0000-0000-000000000002',
    v_model_run_id, 
    v_prediction_id, 
    'SHAP', 
    '{"humidity_pct": 0.21, "new_cases_slope": 0.19, "symptom_search_index": 0.17, "population_density": 0.08}'::jsonb,
    '{"Sensor": 0.35, "Tabular": 0.30, "Text": 0.25, "Image": 0.10}'::jsonb,
    '{"sensor_to_tabular": 0.842, "text_to_tabular": 0.791, "image_to_tabular": 0.613}'::jsonb,
    'High Risk triggered by cross-modal synergy: Environmental humidity (35%) correlated with exponential active case rise (30%) and symptom search surge (25%). Satellite density contributes baseline exposure (10%).',
    91.20
);

-- 23. VISUALIZATIONS
INSERT INTO visualizations (project_id, dataset_id, visualization_type, chart_type, title, x_axis, y_axis, filters, configuration, output_path)
VALUES 
(v_project_id, v_ds_multimodal, 'Temporal Cross-Signal Trend', 'Time-series graph', 'Sensor Humidity vs COVID Active Cases', 'date', 'active_cases_vs_humidity', '{"state": "Andhra Pradesh"}'::jsonb, '{"multi_axis": true, "theme": "plotly_dark"}'::jsonb, 's3://multimodal-bucket/viz/timeseries_sync.html'),
(v_project_id, v_ds_multimodal, 'Cross-Modal Attention Heatmap', 'Heatmap', 'Pairwise Modality Attention Affinity Matrix', 'source_modality', 'target_modality', '{}'::jsonb, '{"colorscale": "Viridis"}'::jsonb, 's3://multimodal-bucket/viz/attention_heatmap.html');

-- 24. DASHBOARDS
INSERT INTO dashboards (project_id, dashboard_name, dashboard_type, description, dashboard_url, layout_config)
VALUES (v_project_id, 'Multimodal Decision Support Dashboard', 'Plotly', 'Interactive web interface displaying live predictions, cross-modal weights, sensor trends, and geographic risk overlays.', 'https://analytics.platform.org/dashboards/covid-multimodal-v1', '{"grid": "3x2", "refresh_rate_sec": 60}'::jsonb);

-- 25. INSIGHTS / FINAL RESULTS
INSERT INTO insights (project_id, experiment_id, model_run_id, insight_type, title, description, evidence, confidence, recommendation)
VALUES (
    v_project_id, 
    v_experiment_id, 
    v_model_run_id, 
    'Epidemiological Anomaly Alert', 
    'Increasing COVID Risk Detected in High-Humidity Urban Clusters', 
    'The multimodal model detected an increasing risk pattern across eastern regional monitoring stations.', 
    'COVID cases increased by 42% over 7 days while sensor humidity exceeded 75% and query volume for symptoms jumped 68%. Cross-modal attention weighted sensor-tabular coupling at 0.84.', 
    91.20, 
    'Increase monitoring in the affected region, deploy mobile testing units, and verify hospital ICU oxygen inventory.'
);

-- 26. PIPELINE RUNS & STAGES (Automated orchestration tracking)
INSERT INTO pipeline_runs (pipeline_run_id, project_id, pipeline_name, started_at, completed_at, current_stage, status)
VALUES (v_pipeline_run_id, v_project_id, 'Automated-Multimodal-Ingestion-to-Inference-Pipeline', CURRENT_TIMESTAMP - INTERVAL '15 minutes', CURRENT_TIMESTAMP, 'Final Results', 'completed');

INSERT INTO pipeline_stages (pipeline_run_id, stage_order, stage_name, start_time, end_time, status, input_reference, output_reference)
VALUES 
(v_pipeline_run_id, 1, 'File Upload', CURRENT_TIMESTAMP - INTERVAL '15 minutes', CURRENT_TIMESTAMP - INTERVAL '14 minutes', 'completed', '5 heterogeneous raw files', 'uploaded_files table'),
(v_pipeline_run_id, 2, 'File Detection', CURRENT_TIMESTAMP - INTERVAL '14 minutes', CURRENT_TIMESTAMP - INTERVAL '13 minutes 30 seconds', 'completed', 'File extensions & MIME inspection', 'text, image, sensor, tabular, tableau'),
(v_pipeline_run_id, 3, 'Validation', CURRENT_TIMESTAMP - INTERVAL '13 minutes 30 seconds', CURRENT_TIMESTAMP - INTERVAL '12 minutes', 'completed', 'Great Expectations validator suite', 'data_quality_reports (Score 96%)'),
(v_pipeline_run_id, 4, 'Cleaning', CURRENT_TIMESTAMP - INTERVAL '12 minutes', CURRENT_TIMESTAMP - INTERVAL '11 minutes', 'completed', 'Raw datasets', 'data_cleaning_runs & cleaned versions'),
(v_pipeline_run_id, 5, 'Feature Extraction', CURRENT_TIMESTAMP - INTERVAL '11 minutes', CURRENT_TIMESTAMP - INTERVAL '9 minutes', 'completed', 'Cleaned datasets', 'features table (BioBERT, ViT, LSTM, TabNet)'),
(v_pipeline_run_id, 6, 'Temporal/Spatial Alignment', CURRENT_TIMESTAMP - INTERVAL '9 minutes', CURRENT_TIMESTAMP - INTERVAL '8 minutes', 'completed', 'Disjoint modality feeds', 'aligned_dataset (10,000 unified rows)'),
(v_pipeline_run_id, 7, 'Attention Alignment', CURRENT_TIMESTAMP - INTERVAL '8 minutes', CURRENT_TIMESTAMP - INTERVAL '5 minutes', 'completed', 'Multi-Head Attention module', 'attention_weights (6 modality pairs)'),
(v_pipeline_run_id, 8, 'Fusion', CURRENT_TIMESTAMP - INTERVAL '5 minutes', CURRENT_TIMESTAMP - INTERVAL '4 minutes', 'completed', 'Aligned embeddings', 'Late fusion unified vector (512-d)'),
(v_pipeline_run_id, 9, 'Training & Validation', CURRENT_TIMESTAMP - INTERVAL '4 minutes', CURRENT_TIMESTAMP - INTERVAL '2 minutes', 'completed', 'Train & Val splits (70/15)', 'Trained model checkpoint v2.1'),
(v_pipeline_run_id, 10, 'Testing & Evaluation', CURRENT_TIMESTAMP - INTERVAL '2 minutes', CURRENT_TIMESTAMP - INTERVAL '1 minute', 'completed', 'Test split (15%)', 'model_evaluations (91.2% Accuracy)'),
(v_pipeline_run_id, 11, 'Explainability', CURRENT_TIMESTAMP - INTERVAL '1 minute', CURRENT_TIMESTAMP - INTERVAL '30 seconds', 'completed', 'SHAP explainer + attention weights', 'Modality attribution (35%, 30%, 25%, 10%)'),
(v_pipeline_run_id, 12, 'Visualization & Dashboard', CURRENT_TIMESTAMP - INTERVAL '30 seconds', CURRENT_TIMESTAMP - INTERVAL '10 seconds', 'completed', 'Evaluation & Prediction records', 'Plotly interactive UI updated'),
(v_pipeline_run_id, 13, 'Final Results', CURRENT_TIMESTAMP - INTERVAL '10 seconds', CURRENT_TIMESTAMP, 'completed', 'All module outputs', 'Actionable recommendation generated');

-- 27. MODEL VERSIONING / MLFLOW INTEGRATION
INSERT INTO model_versions (model_run_id, version_number, model_path, framework, parameters, metrics, deployment_status, mlflow_run_id, mlflow_artifact_uri)
VALUES (v_model_run_id, 'v2.1-prod', 's3://multimodal-bucket/models/crossmodal_attention_v2_1.pt', 'PyTorch 2.2 / HuggingFace', '{"heads": 8, "lr": 0.0001, "fusion": "late"}'::jsonb, '{"accuracy": 0.912, "f1_score": 0.8977, "roc_auc": 0.958}'::jsonb, 'production', 'mlflow_run_7f8a9b1c', 's3://mlflow-artifacts/experiments/1/models/crossmodal_attention_v2_1');

END $$;
