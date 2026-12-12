-- =============================================================================
-- SYSTEM: Cross-Modal Attention Alignment for Heterogeneous Signal Fusion
-- PURPOSE: Analytical, Operational, and Diagnostic SQL Queries (Queries A to M)
-- =============================================================================

-- -----------------------------------------------------------------------------
-- QUERY A: List all files uploaded for a project
-- -----------------------------------------------------------------------------
SELECT 
    f.file_id,
    p.project_name,
    f.original_filename,
    f.file_extension,
    pg_size_pretty(f.file_size) AS formatted_size,
    f.detected_modality,
    f.upload_status,
    f.uploaded_at
FROM uploaded_files f
JOIN projects p ON f.project_id = p.project_id
WHERE p.project_name = 'COVID Multimodal Risk Surveillance'
ORDER BY f.uploaded_at ASC;


-- -----------------------------------------------------------------------------
-- QUERY B: Show the detected modality of every file
-- -----------------------------------------------------------------------------
SELECT 
    original_filename,
    file_extension,
    mime_type,
    UPPER(detected_modality) AS detected_modality,
    CASE 
        WHEN detected_modality = 'sensor'  THEN 'Time-Series Resampling & LSTM Encoder'
        WHEN detected_modality = 'tabular' THEN 'TabNet / Robust Scaling & Target Encoding'
        WHEN detected_modality = 'text'    THEN 'BioClinicalBERT Tokenizer & Transformer'
        WHEN detected_modality = 'image'   THEN 'Vision Transformer (ViT-B/16)'
        WHEN detected_modality = 'tableau' THEN 'Tableau XML / Hyper Data Extractor'
        ELSE 'Generic Preprocessor'
    END AS assigned_pipeline,
    upload_status
FROM uploaded_files
ORDER BY detected_modality;


-- -----------------------------------------------------------------------------
-- QUERY C: Show data-quality problems
-- -----------------------------------------------------------------------------
SELECT 
    d.dataset_name,
    d.dataset_type,
    q.total_rows,
    q.missing_values,
    q.duplicate_records,
    q.invalid_records,
    q.outlier_count,
    q.quality_score,
    q.validation_status,
    q.invalid_data_types,
    q.generated_at
FROM data_quality_reports q
JOIN datasets d ON q.dataset_id = d.dataset_id
WHERE q.missing_values > 0 OR q.duplicate_records > 0 OR q.outlier_count > 0
ORDER BY q.quality_score ASC;


-- -----------------------------------------------------------------------------
-- QUERY D: Show cleaning operations performed
-- -----------------------------------------------------------------------------
SELECT 
    d.dataset_name,
    c.operation_name,
    c.operation_type,
    c.rows_before,
    c.rows_after,
    (c.rows_before - c.rows_after) AS rows_removed,
    c.columns_before,
    c.columns_after,
    c.parameters,
    c.status,
    c.executed_at
FROM data_cleaning_runs c
JOIN datasets d ON c.dataset_id = d.dataset_id
ORDER BY c.executed_at ASC;


-- -----------------------------------------------------------------------------
-- QUERY E: Show available datasets and their version lineage
-- -----------------------------------------------------------------------------
SELECT 
    d.dataset_id,
    d.dataset_name,
    d.dataset_type,
    v.version_number,
    v.preprocessing_status,
    d.number_of_rows,
    d.number_of_columns,
    d.target_column,
    v.storage_path
FROM datasets d
LEFT JOIN dataset_versions v ON d.dataset_id = v.dataset_id
ORDER BY d.dataset_type, v.created_at DESC;


-- -----------------------------------------------------------------------------
-- QUERY F: Show attention scores between modalities (Research Novelty)
-- -----------------------------------------------------------------------------
SELECT 
    r.model_name,
    w.source_modality,
    w.target_modality,
    w.source_feature,
    w.target_feature,
    ROUND(w.attention_score, 4) AS cross_modal_attention_weight,
    REPEAT('█', CAST(w.attention_score * 20 AS INT)) AS visual_weight_bar
FROM attention_weights w
JOIN attention_alignment_runs r ON w.attention_run_id = r.attention_run_id
ORDER BY w.attention_score DESC;


-- -----------------------------------------------------------------------------
-- QUERY G: Show fusion experiments
-- -----------------------------------------------------------------------------
SELECT 
    f.fusion_id,
    p.project_name,
    a.model_name AS attention_model,
    f.fusion_type,
    f.fusion_method,
    f.input_modalities,
    f.output_dimension,
    f.output_path,
    f.status,
    f.created_at
FROM fusion_runs f
JOIN projects p ON f.project_id = p.project_id
JOIN attention_alignment_runs a ON f.attention_run_id = a.attention_run_id
ORDER BY f.created_at DESC;


-- -----------------------------------------------------------------------------
-- QUERY H: Compare model performance across architectures
-- -----------------------------------------------------------------------------
SELECT 
    m.model_name,
    m.algorithm,
    m.version,
    e.accuracy,
    e.precision,
    e.recall,
    e.f1_score,
    e.roc_auc,
    m.training_time AS train_duration_sec,
    s.split_type
FROM model_evaluations e
JOIN model_runs m ON e.model_run_id = m.model_run_id
JOIN data_splits s ON e.split_id = s.split_id
ORDER BY e.f1_score DESC;


-- -----------------------------------------------------------------------------
-- QUERY I: Show the best-performing model
-- -----------------------------------------------------------------------------
SELECT 
    m.model_run_id,
    m.model_name,
    m.algorithm,
    m.version,
    e.accuracy,
    e.precision,
    e.recall,
    e.f1_score,
    e.roc_auc,
    mv.deployment_status,
    mv.mlflow_run_id,
    m.model_path
FROM model_runs m
JOIN model_evaluations e ON m.model_run_id = e.model_run_id
LEFT JOIN model_versions mv ON m.model_run_id = mv.model_run_id
WHERE e.split_id IN (SELECT split_id FROM data_splits WHERE split_type = 'testing')
ORDER BY e.f1_score DESC, e.accuracy DESC
LIMIT 1;


-- -----------------------------------------------------------------------------
-- QUERY J: Show final predictions
-- -----------------------------------------------------------------------------
SELECT 
    p.prediction_id,
    p.record_id,
    d.dataset_name,
    m.model_name,
    p.actual_value,
    p.predicted_value,
    ROUND(p.prediction_probability, 4) AS probability,
    p.confidence_score || '%' AS confidence,
    p.prediction_status,
    p.created_at
FROM predictions p
JOIN model_runs m ON p.model_run_id = m.model_run_id
JOIN datasets d ON p.dataset_id = d.dataset_id
ORDER BY p.created_at DESC;


-- -----------------------------------------------------------------------------
-- QUERY K: Show modality importance for a prediction (Explainability)
-- -----------------------------------------------------------------------------
SELECT 
    p.record_id,
    p.predicted_value,
    p.confidence_score AS prediction_confidence,
    ex.method AS explainability_method,
    ex.modality_importance->>'Sensor'  AS sensor_contribution_pct,
    ex.modality_importance->>'Tabular' AS tabular_contribution_pct,
    ex.modality_importance->>'Text'    AS text_contribution_pct,
    ex.modality_importance->>'Image'   AS image_contribution_pct,
    ex.explanation_text
FROM explainability_results ex
JOIN predictions p ON ex.prediction_id = p.prediction_id
ORDER BY p.created_at DESC;


-- -----------------------------------------------------------------------------
-- QUERY L: Show final insights and recommendations
-- -----------------------------------------------------------------------------
SELECT 
    i.insight_id,
    p.project_name,
    i.insight_type,
    i.title,
    i.description,
    i.evidence,
    i.confidence || '%' AS confidence,
    i.recommendation,
    i.created_at
FROM insights i
JOIN projects p ON i.project_id = p.project_id
ORDER BY i.confidence DESC, i.created_at DESC;


-- -----------------------------------------------------------------------------
-- QUERY M: Show complete pipeline execution status
-- -----------------------------------------------------------------------------
SELECT 
    r.pipeline_name,
    r.status AS overall_status,
    s.stage_order,
    s.stage_name,
    s.status AS stage_status,
    s.start_time,
    s.end_time,
    ROUND(EXTRACT(EPOCH FROM (s.end_time - s.start_time))::NUMERIC, 2) AS duration_seconds,
    s.input_reference,
    s.output_reference
FROM pipeline_stages s
JOIN pipeline_runs r ON s.pipeline_run_id = r.pipeline_run_id
ORDER BY s.stage_order ASC;


-- -----------------------------------------------------------------------------
-- BONUS QUERY: Formatted Multimodal Summary Card (Matches User Specification)
-- -----------------------------------------------------------------------------
SELECT 
    '----------------------------------------' || E'\n' ||
    'MULTIMODAL ANALYSIS RESULT' || E'\n' ||
    '----------------------------------------' || E'\n' ||
    'Files analyzed: ' || (SELECT COUNT(*) FROM uploaded_files) || E'\n\n' ||
    'Modalities:' || E'\n' ||
    'Text    ' || CASE WHEN EXISTS (SELECT 1 FROM uploaded_files WHERE detected_modality = 'text') THEN '✓' ELSE '✗' END || E'\n' ||
    'Image   ' || CASE WHEN EXISTS (SELECT 1 FROM uploaded_files WHERE detected_modality = 'image') THEN '✓' ELSE '✗' END || E'\n' ||
    'Sensor  ' || CASE WHEN EXISTS (SELECT 1 FROM uploaded_files WHERE detected_modality = 'sensor') THEN '✓' ELSE '✗' END || E'\n' ||
    'Tabular ' || CASE WHEN EXISTS (SELECT 1 FROM uploaded_files WHERE detected_modality = 'tabular') THEN '✓' ELSE '✗' END || E'\n' ||
    'Tableau ' || CASE WHEN EXISTS (SELECT 1 FROM uploaded_files WHERE detected_modality = 'tableau') THEN '✓' ELSE '✗' END || E'\n\n' ||
    'Data Quality: ' || ROUND((SELECT AVG(quality_score) FROM data_quality_reports), 0) || '%' || E'\n\n' ||
    'Prediction: ' || (SELECT predicted_value FROM predictions LIMIT 1) || E'\n' ||
    'Confidence: ' || ROUND((SELECT confidence_score FROM predictions LIMIT 1), 0) || '%' || E'\n\n' ||
    'MODALITY CONTRIBUTION:' || E'\n' ||
    'Sensor   ' || COALESCE((SELECT (modality_importance->>'Sensor')::NUMERIC * 100 FROM explainability_results LIMIT 1)::TEXT, '0') || '%' || E'\n' ||
    'Tabular  ' || COALESCE((SELECT (modality_importance->>'Tabular')::NUMERIC * 100 FROM explainability_results LIMIT 1)::TEXT, '0') || '%' || E'\n' ||
    'Text     ' || COALESCE((SELECT (modality_importance->>'Text')::NUMERIC * 100 FROM explainability_results LIMIT 1)::TEXT, '0') || '%' || E'\n' ||
    'Image    ' || COALESCE((SELECT (modality_importance->>'Image')::NUMERIC * 100 FROM explainability_results LIMIT 1)::TEXT, '0') || '%' || E'\n\n' ||
    'KEY FINDINGS:' || E'\n' ||
    '1. ' || (SELECT evidence FROM insights LIMIT 1) || E'\n\n' ||
    'RECOMMENDATION:' || E'\n' ||
    (SELECT recommendation FROM insights LIMIT 1) || E'\n\n' ||
    'MODEL PERFORMANCE:' || E'\n' ||
    'Accuracy:  ' || ROUND((SELECT accuracy * 100 FROM model_evaluations ORDER BY f1_score DESC LIMIT 1), 1) || '%' || E'\n' ||
    'Precision: ' || ROUND((SELECT precision * 100 FROM model_evaluations ORDER BY f1_score DESC LIMIT 1), 1) || '%' || E'\n' ||
    'Recall:    ' || ROUND((SELECT recall * 100 FROM model_evaluations ORDER BY f1_score DESC LIMIT 1), 1) || '%' || E'\n' ||
    'F1 Score:  ' || ROUND((SELECT f1_score * 100 FROM model_evaluations ORDER BY f1_score DESC LIMIT 1), 1) || '%' || E'\n' ||
    '----------------------------------------' AS analysis_summary_report;
