/**
 * Mirrors backend `app.core.enums` + key Pydantic shapes (FastAPI JSON).
 * Keep aligned with the API — unknown strings fall through where we use string + narrow in UI.
 */

export const WORKFLOW_STATES = [
  "DRAFT",
  "SUBMITTED",
  "INCOMPLETE",
  "READY_FOR_REVIEW",
  "REVIEW_COMPLETED",
  "REJECTED",
  "APPROVED_FOR_ENROLLMENT",
  "ENROLLMENT_OPEN",
  "ENROLLMENT_CLOSED",
  "PENDING_COMMITTEE_DECISION",
  "DECISION_CONFIRMED",
  "ANNOUNCED",
  "CANCELLED",
] as const;

export type WorkflowState = (typeof WORKFLOW_STATES)[number];

export type EnrollmentRecommendation = "OPEN" | "CANCEL" | "COMMITTEE";

export type CommitteeDecision = "APPROVE" | "REJECT";

export type EnrollmentHumanResolution = "OPEN" | "CANCEL";

export type DocType =
  | "SYLLABUS_PDF"
  | "DEGREE_CERTIFICATE_PDF"
  | "SAFETY_PLAN_PDF"
  | "BROCHURE"
  | "ANNOUNCEMENT"
  | "TEACHER_STATUS_EMAIL";

export const WORKFLOW_EVENT_TYPES = [
  "SUBMIT",
  "INTAKE_RERUN",
  "COMMITTEE_CONFIRM",
  "AUTHORIZE_ENROLLMENT",
  "OPEN_ENROLLMENT",
  "CLOSE_ENROLLMENT",
  "SET_ENROLLMENT_COUNT",
  "RUN_ENROLLMENT_DECISION",
  "CONFIRM_ENROLLMENT_RECOMMENDATION",
  "RESOLVE_COMMITTEE_ENROLLMENT",
  "GENERATE_DOCUMENTS",
  "PUBLISH_ANNOUNCEMENT",
  "CANCEL_OPERATIONAL",
] as const;

export type WorkflowEventType = (typeof WORKFLOW_EVENT_TYPES)[number];

export interface Season {
  id: string;
  label: string;
  starts_on: string | null;
  ends_on: string | null;
  created_at: string;
}

export interface HumanConfirmation {
  acknowledged: boolean;
  acknowledged_by: string;
}

export interface IntakeFieldError {
  field_key: string;
  code: string;
  message: string;
}

export interface IntakeRiskFlag {
  code: string;
  message: string;
}

export interface IntakeAgentOutput {
  is_complete: boolean;
  missing_required_fields: string[];
  missing_required_doc_types: string[];
  field_errors: IntakeFieldError[];
  risk_flags: IntakeRiskFlag[];
}

export interface IntakeRunRead {
  id: string;
  created_at: string;
  output: IntakeAgentOutput;
}

export interface ReviewStructured {
  headline: string;
  key_facts: string[];
  missing_or_risks: string[];
  open_questions: string[];
}

export interface ReviewSummaryRead {
  id: string;
  application_id: string;
  version: number;
  /** API may expose `structured` (serialized field name) or legacy `structured_json`. */
  structured?: ReviewStructured;
  structured_json?: ReviewStructured;
  markdown: string;
  created_at: string;
}

export function reviewStructured(summary: ReviewSummaryRead | null): ReviewStructured | null {
  if (!summary) return null;
  return summary.structured ?? summary.structured_json ?? null;
}

export interface EnrollmentDecisionOutput {
  recommended_decision: EnrollmentRecommendation;
  reason_codes: string[];
  borderline: boolean;
  metrics: Record<string, number>;
}

export interface EnrollmentDecisionRead {
  id: string;
  created_at: string;
  output: EnrollmentDecisionOutput;
}

export interface GeneratedDocumentRead {
  id: string;
  application_id: string;
  doc_type: DocType;
  version: number;
  title: string;
  body_markdown: string;
  body_markdown_polished: string | null;
  renderer_version: string;
  llm_polish: boolean;
  created_at: string;
}

export interface ApplicationDocumentRead {
  id: string;
  application_id: string;
  doc_type: DocType;
  original_filename: string;
  mime_type: string;
  size_bytes: number;
  uploaded_at: string;
}

export interface WorkflowEventRead {
  id: string;
  from_state: WorkflowState | null;
  to_state: WorkflowState;
  event_type: WorkflowEventType | string;
  actor: string;
  payload_json: Record<string, unknown>;
  created_at: string;
}

export interface ApplicationRead {
  id: string;
  season_id: string;
  workflow_state: WorkflowState;
  proposed_club_name: string;
  teacher_name: string;
  teacher_email: string;
  meeting_schedule_text: string | null;
  class_day_of_week: string | null;
  class_time_text: string | null;
  room_or_location_text: string;
  start_date: string;
  end_date: string;
  fee_amount: number | null;
  target_size: number | null;
  session_count: number | null;
  course_outline: string | null;
  required_materials: string | null;
  teacher_cost_total: number | null;
  total_cost: number | null;
  minimum_required_students: number | null;
  calculated_fee_amount: number | null;
  enrollment_count: number;
  committee_decision: CommitteeDecision | null;
  committee_notes: string;
  committee_confirmed_at: string | null;
  enrollment_decision_resolved: EnrollmentHumanResolution | null;
  enrollment_resolution_notes: string;
  enrollment_resolution_confirmed_at: string | null;
  announcement_published_at: string | null;
  announcement_published_by: string | null;
  latest_intake_is_complete: boolean | null;
  latest_enrollment_recommendation: EnrollmentRecommendation | null;
  latest_review_summary_version: number | null;
  created_at: string;
  updated_at: string;
}

export interface ApplicationAggregate {
  application: ApplicationRead;
  documents: ApplicationDocumentRead[];
  latest_intake_run: IntakeRunRead | null;
  latest_review_summary: ReviewSummaryRead | null;
  latest_enrollment_decision: EnrollmentDecisionRead | null;
  latest_generated_documents: Partial<Record<DocType, GeneratedDocumentRead | null>>;
  workflow_timeline: WorkflowEventRead[];
}

export const GENERATED_SLICE_DOC_TYPES: DocType[] = ["BROCHURE", "ANNOUNCEMENT", "TEACHER_STATUS_EMAIL"];
