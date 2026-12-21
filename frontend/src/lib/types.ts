export interface PaperInput {
  paper_id: string;
  title: string;
  authors: string;
  year?: number | null;
  venue: string;
  abstract: string;
  domain?: string;
}

export interface Agent1PaperExtraction {
  paper_id: string;
  title: string;
  shorthand_mdr: string;
  methodology: string;
  dataset: string;
  sample_size: string;
  evaluation_metrics: string[];
  hardware_latency: string;
  limitations: string;
  missing_fields_flagged: string[];
}

export interface Agent1Output {
  prompt_id: string;
  prompt_techniques: string[];
  extractions: Agent1PaperExtraction[];
  schema_valid: boolean;
  latency_ms: number;
}

export interface MatrixRow {
  paper_id: string;
  paper_and_method: string;
  dataset_and_scale: string;
  metrics_and_results: string;
  limitations_and_tradeoffs: string;
}

export interface Agent2Output {
  prompt_id: string;
  prompt_techniques: string[];
  columns: string[];
  rows: MatrixRow[];
  markdown_table: string;
  comparative_insights: string[];
  latency_ms: number;
}

export interface AuditFinding {
  paper_id: string;
  field: string;
  extracted_value: string;
  status: "VERIFIED" | "FALLBACK_CORRECT" | "HALLUCINATION_FLAGGED";
  evidence: string;
}

export interface ResearchGap {
  gap_id: string;
  title: string;
  rationale: string;
  feasibility_one_semester: "High" | "Medium";
  suggested_methodology: string;
  target_dataset: string;
  expected_metric: string;
  grounded_in_papers: string[];
}

export interface Agent3Output {
  prompt_id: string;
  prompt_techniques: string[];
  chain_of_thought: string[];
  safety_audit_status: "PASS" | "FLAGGED_AND_CORRECTED" | "WARNING";
  grounding_score: number;
  hallucinations_detected: number;
  audit_findings: AuditFinding[];
  research_gaps: ResearchGap[];
  advisor_summary: string;
  latency_ms: number;
}

export interface ZeroShotBaselineOutput {
  prompt_id: string;
  raw_summary: string;
  diagnosed_flaws: string[];
  schema_compliant: boolean;
  missing_fields_count: number;
}

export interface SynthesisResponse {
  system_version: string;
  provider_used: string;
  model_used: string;
  paper_count: number;
  total_latency_ms: number;
  agent1: Agent1Output;
  agent2: Agent2Output;
  agent3: Agent3Output;
  zero_shot_baseline: ZeroShotBaselineOutput | null;
  export_markdown: string;
}

export interface PromptLibraryEntry {
  id: string;
  stage: string;
  name: string;
  agent_role: string;
  techniques: string[];
  purpose: string;
  system_prompt: string;
  user_template: string;
  expected_improvement: string;
}

export interface PresetGroup {
  id: string;
  name: string;
  paper_ids: string[];
}

export interface PresetsResponse {
  benchmark_name: string;
  preset_groups: PresetGroup[];
  papers: PaperInput[];
}

export interface BenchmarkResults {
  benchmark_name: string;
  evaluation_mode: string;
  executed_at_utc: string;
  total_papers: number;
  total_absent_parameters_in_ground_truth: number;
  headline_metrics: {
    hexscholar_extraction_accuracy_pct: number;
    schema_compliance_pct: number;
    missing_field_fallback_accuracy_pct: number;
    grounding_score_pct: number;
    guardrail_hallucination_detection_recall_pct: number;
    guardrail_hallucination_detection_precision_pct: number;
    post_audit_residual_hallucinations: number;
    end_to_end_latency_ms?: number;
  };
  adversarial_stress_test: {
    total_injected_hallucinations: number;
    hallucinations_caught: number;
    false_positives_on_clean: number;
    detection_recall_pct: number;
    detection_precision_pct: number;
    clean_grounding_score_pct: number;
    post_sanitization_grounding_pct: number;
    residual_hallucinations_after_audit: number;
  };
  stage_comparison: Array<{
    stage: string;
    prompt_id: string;
    schema_compliance_pct: number;
    missing_field_fallback_pct: number;
    guardrail_hallucination_catch_pct: number;
    structured_4col_matrix: boolean;
    verified_cot_gaps: boolean;
    evaluation_basis: string;
  }>;
  domain_summary: Array<{
    domain: string;
    paper_count: number;
    avg_extraction_accuracy_pct: number;
  }>;
  per_paper_results: Array<{
    paper_id: string;
    domain: string;
    title: string;
    shorthand_mdr: string;
    field_accuracy_pct: number;
    dataset_ok: boolean;
    sample_ok: boolean;
    latency_ok: boolean;
    metrics_ok: boolean;
    limitations_ok: boolean;
    missing_fields_flagged: string[];
  }>;
}
