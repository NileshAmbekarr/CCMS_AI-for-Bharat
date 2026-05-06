/**
 * JudgeAI CCMS — TypeScript Type Definitions
 * Shared types matching the backend API contracts.
 */

// ─── Auth Types ─────────────────────────────────────────────

export type UserRole = "UPLOADER" | "REVIEWER" | "VIEWER";

export interface LoginRequest {
  username: string;
  password: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
  role: UserRole;
  username: string;
  full_name: string;
  expires_in: number;
}

export interface AuthUser {
  user_id: string;
  username: string;
  full_name: string;
  role: UserRole;
  token: string;
}

// ─── PDF Intake Types ───────────────────────────────────────

export interface UploadResponse {
  job_id: string;
  status: string;
  estimated_seconds: number;
}

export interface StatusResponse {
  job_id: string;
  status: string;
  case_id: string | null;
  pdf_type: string | null;
  total_pages: number | null;
  error_message: string | null;
}

// ─── Extraction Types ───────────────────────────────────────

export interface BBox {
  page: number;
  x0: number;
  y0: number;
  x1: number;
  y1: number;
}

export interface ExtractedField {
  value: string;
  confidence: number;
  source_text: string;
  bbox?: BBox;
}

export interface KeyDirection {
  direction: string;
  action_type: "COMPLIANCE" | "APPEAL" | "INFORMATION";
  responsible_dept: string;
  explicit_deadline: string | null;
  confidence: number;
  source_text: string;
  bbox?: BBox;
}

export interface ExtractionData {
  case_number: ExtractedField;
  case_title: ExtractedField;
  court: ExtractedField;
  date_of_order: ExtractedField;
  parties: {
    petitioner: ExtractedField;
    respondent: ExtractedField;
  };
  key_directions: KeyDirection[];
  appeal_limitation_days: number;
  appeal_deadline: string;
  urgency_flag: "urgent" | "watch" | "normal";
  overall_confidence: number;
}

// ─── Verification Types ─────────────────────────────────────

export type FieldAction = "approve" | "edit" | "reject";

export interface FieldDecision {
  action: FieldAction;
  original_value: string | null;
  edited_value: string | null;
  decided_at: string;
}

export interface QueueItem {
  case_id: string;
  extraction_id: string;
  case_number: string | null;
  pdf_filename: string;
  urgency: "urgent" | "watch" | "normal";
  uploaded_at: string;
  appeal_deadline: string | null;
  overall_confidence: number | null;
  review_status: string;
  total_pages: number | null;
}

export interface CaseReviewData {
  case_id: string;
  extraction_id: string;
  pdf_filename: string;
  pdf_storage_path: string;
  pdf_type: string;
  total_pages: number;
  extracted: ExtractionData;
  field_decisions: Record<string, FieldDecision>;
  overall_confidence: number;
  prompt_version: string;
  review_status: string;
  mock_cis_data: Record<string, string> | null;
}

// ─── Dashboard Types ────────────────────────────────────────

export interface DashboardCase {
  record_id: string;
  case_number: string;
  case_title: string;
  court: string;
  date_of_order: string;
  parties_petitioner: string;
  parties_respondent: string;
  key_directions: KeyDirection[];
  action_type: "compliance" | "appeal" | "information";
  responsible_department: string;
  appeal_deadline: string | null;
  urgency_flag: "urgent" | "watch" | "normal";
  days_remaining: number | null;
  verified_at: string;
  reviewer_notes: string | null;
}

export interface DashboardSummary {
  total_verified: number;
  urgent: number;
  due_this_week: number;
  pending_review: number;
  departments: Record<string, number>;
  last_updated: string;
}
