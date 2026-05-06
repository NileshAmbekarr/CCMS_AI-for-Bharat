/**
 * JudgeAI CCMS — Verification Page (Split-Screen)
 * The core feature: PDF viewer (left) + extracted fields (right).
 * Click a field → PDF scrolls to and highlights the source text.
 */

"use client";

import { useState, useEffect, useCallback, useRef } from "react";
import { useParams, useRouter } from "next/navigation";
import Navbar from "@/components/Navbar";
import { useAuth } from "@/lib/auth";
import api, { API_BASE_URL } from "@/lib/api";
import type { CaseReviewData, FieldAction, ExtractedField, KeyDirection } from "@/lib/types";
import {
  CheckCircle2,
  XCircle,
  Pencil,
  Send,
  ArrowLeft,
  Gauge,
  FileText,
  AlertTriangle,
  Eye,
  Loader2,
  ChevronDown,
  ChevronUp,
  Save,
  X,
  Check,
} from "lucide-react";

interface FieldState {
  action: FieldAction | null;
  editedValue: string;
}

export default function VerifyPage() {
  const { caseId } = useParams<{ caseId: string }>();
  const router = useRouter();
  const { user } = useAuth();

  const [caseData, setCaseData] = useState<CaseReviewData | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState("");
  const [fieldStates, setFieldStates] = useState<Record<string, FieldState>>({});
  const [selectedField, setSelectedField] = useState<string | null>(null);
  const [activeHighlight, setActiveHighlight] = useState<{ page: number; x0: number; y0: number; x1: number; y1: number } | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [reviewerNotes, setReviewerNotes] = useState("");
  const [showSubmitModal, setShowSubmitModal] = useState(false);
  const [editingField, setEditingField] = useState<string | null>(null);
  const [editValue, setEditValue] = useState("");
  const [expandedSections, setExpandedSections] = useState<Record<string, boolean>>({
    details: true,
    parties: true,
    directions: true,
    deadlines: true,
  });

  const iframeRef = useRef<HTMLIFrameElement>(null);
  const editInputRef = useRef<HTMLInputElement>(null);
  const pdfBaseUrl = useRef<string>("");
  const [pdfPage, setPdfPage] = useState<number>(1);
  const lastNavigatedPage = useRef<number>(1);

  // Navigate PDF when pdfPage changes — only reloads when page actually differs
  useEffect(() => {
    if (!iframeRef.current || !pdfBaseUrl.current) return;
    if (pdfPage === lastNavigatedPage.current) return;
    lastNavigatedPage.current = pdfPage;
    // Set src with hash to navigate to the target page
    iframeRef.current.src = `${pdfBaseUrl.current}#page=${pdfPage}`;
  }, [pdfPage]);

  // Fetch case data
  useEffect(() => {
    if (!caseId) return;

    const fetchCase = async () => {
      setIsLoading(true);
      try {
        const res = await api.get(`/api/verify/${caseId}`);
        setCaseData(res.data);

        // Initialize field states from existing decisions
        const existing = res.data.field_decisions || {};
        const states: Record<string, FieldState> = {};
        for (const [key, val] of Object.entries(existing)) {
          const decision = val as { action: FieldAction; edited_value?: string };
          states[key] = {
            action: decision.action as FieldAction,
            editedValue: decision.edited_value || "",
          };
        }
        setFieldStates(states);
      } catch (err: unknown) {
        const axiosError = err as { response?: { data?: { detail?: string } } };
        setError(axiosError.response?.data?.detail || "Failed to load case");
      } finally {
        setIsLoading(false);
      }
    };

    fetchCase();
  }, [caseId]);

  // Focus edit input when editing starts
  useEffect(() => {
    if (editingField && editInputRef.current) {
      editInputRef.current.focus();
      editInputRef.current.select();
    }
  }, [editingField]);

  // Handle field action
  const handleFieldAction = useCallback(
    async (fieldName: string, action: FieldAction, value?: string) => {
      setFieldStates((prev) => ({
        ...prev,
        [fieldName]: {
          action,
          editedValue: value || prev[fieldName]?.editedValue || "",
        },
      }));

      try {
        await api.patch(`/api/verify/${caseId}/fields`, {
          fields: [
            {
              field_name: fieldName,
              action,
              value: action === "edit" ? value : null,
            },
          ],
        });
      } catch {
        // Revert on error
        setFieldStates((prev) => ({
          ...prev,
          [fieldName]: { action: null, editedValue: "" },
        }));
      }
    },
    [caseId]
  );

  // Handle field selection and PDF navigation
  const handleFieldSelect = useCallback(
    (fieldName: string, field: ExtractedField | KeyDirection) => {
      setSelectedField(fieldName);
      if ("bbox" in field && field.bbox) {
        setActiveHighlight(field.bbox);
        // Navigate PDF to the correct page using state (not direct src mutation)
        if (field.bbox.page) {
          setPdfPage(field.bbox.page);
        }
      } else {
        setActiveHighlight(null);
      }
    },
    []
  );

  // Start editing a field
  const startEditing = useCallback(
    (fieldName: string, currentValue: string) => {
      setEditingField(fieldName);
      setEditValue(currentValue);
    },
    []
  );

  // Save edit
  const saveEdit = useCallback(
    (fieldName: string) => {
      if (editValue.trim()) {
        handleFieldAction(fieldName, "edit", editValue.trim());
      }
      setEditingField(null);
      setEditValue("");
    },
    [editValue, handleFieldAction]
  );

  // Cancel edit
  const cancelEdit = useCallback(() => {
    setEditingField(null);
    setEditValue("");
  }, []);

  // Submit verification
  const handleSubmit = useCallback(async () => {
    setIsSubmitting(true);
    try {
      await api.post(`/api/verify/${caseId}/submit`, {
        reviewer_notes: reviewerNotes || null,
      });
      router.push("/review-queue");
    } catch (err: unknown) {
      const axiosError = err as { response?: { data?: { detail?: string } } };
      setError(axiosError.response?.data?.detail || "Submission failed");
    } finally {
      setIsSubmitting(false);
    }
  }, [caseId, reviewerNotes, router]);

  const getConfidenceColor = (conf: number) => {
    if (conf >= 0.85) return "confidence-high";
    if (conf >= 0.6) return "confidence-medium";
    return "confidence-low";
  };

  const getConfidenceBg = (conf: number) => {
    if (conf >= 0.85) return "bg-green-500/10 border-green-500/20";
    if (conf >= 0.6) return "bg-amber-500/10 border-amber-500/20";
    return "bg-red-500/10 border-red-500/20";
  };

  const getActionBadge = (action: FieldAction | null) => {
    switch (action) {
      case "approve":
        return <span className="flex items-center gap-1 text-xs font-semibold text-green-400"><CheckCircle2 className="h-3 w-3" /> Approved</span>;
      case "edit":
        return <span className="flex items-center gap-1 text-xs font-semibold text-blue-400"><Pencil className="h-3 w-3" /> Edited</span>;
      case "reject":
        return <span className="flex items-center gap-1 text-xs font-semibold text-red-400"><XCircle className="h-3 w-3" /> Rejected</span>;
      default:
        return <span className="text-xs text-slate-500">Pending</span>;
    }
  };

  const toggleSection = (section: string) => {
    setExpandedSections((prev) => ({ ...prev, [section]: !prev[section] }));
  };

  // Count progress
  const totalFields = caseData?.extracted
    ? 4 + 2 + (caseData.extracted.key_directions?.length || 0)
    : 0;
  const decidedFields = Object.values(fieldStates).filter((f) => f.action).length;
  const progress = totalFields > 0 ? Math.round((decidedFields / totalFields) * 100) : 0;

  if (!user) return null;

  // Loading state
  if (isLoading) {
    return (
      <div className="min-h-screen bg-navy-950">
        <Navbar />
        <div className="flex items-center justify-center h-[calc(100vh-64px)]">
          <div className="flex flex-col items-center gap-4">
            <Loader2 className="h-8 w-8 text-gold animate-spin" />
            <span className="text-sm text-slate-400">Loading case data...</span>
          </div>
        </div>
      </div>
    );
  }

  if (error || !caseData) {
    return (
      <div className="min-h-screen bg-navy-950">
        <Navbar />
        <div className="flex items-center justify-center h-[calc(100vh-64px)]">
          <div className="text-center">
            <AlertTriangle className="h-12 w-12 text-red-400 mx-auto mb-4" />
            <h2 className="text-lg font-semibold text-white">{error || "Case not found"}</h2>
            <button onClick={() => router.push("/review-queue")} className="btn-secondary mt-4">
              Back to Queue
            </button>
          </div>
        </div>
      </div>
    );
  }

  const extracted = caseData.extracted;

  // Helper to render a single field card
  const renderFieldCard = (
    fieldName: string,
    label: string,
    field: ExtractedField | undefined,
  ) => {
    if (!field) return null;
    const state = fieldStates[fieldName];
    const isSelected = selectedField === fieldName;
    const isCurrentlyEditing = editingField === fieldName;

    return (
      <div
        key={fieldName}
        className={`field-card rounded-lg border-2 p-3 transition-all cursor-pointer ${
          isSelected
            ? "field-card-selected border-gold bg-gold/10 shadow-[0_0_15px_rgba(212,175,55,0.15)]"
            : state?.action
              ? "border-slate-800/50 bg-slate-800/20"
              : "border-slate-800 hover:border-slate-600"
        }`}
        onClick={() => handleFieldSelect(fieldName, field)}
      >
        <div className="flex items-start justify-between mb-2">
          <div className="flex items-center gap-2">
            <span className="text-xs font-medium text-slate-500 uppercase tracking-wider">{label}</span>
            <span className={`inline-flex items-center gap-1 rounded-full border px-1.5 py-0.5 text-[0.625rem] font-semibold ${getConfidenceBg(field.confidence)}`}>
              <Gauge className="h-2.5 w-2.5" />
              <span className={getConfidenceColor(field.confidence)}>
                {Math.round(field.confidence * 100)}%
              </span>
            </span>
          </div>
          {getActionBadge(state?.action || null)}
        </div>

        {/* Value or Edit Input */}
        {isCurrentlyEditing ? (
          <div className="flex items-center gap-2 mb-2" onClick={(e) => e.stopPropagation()}>
            <input
              ref={editInputRef}
              type="text"
              value={editValue}
              onChange={(e) => setEditValue(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter") saveEdit(fieldName);
                if (e.key === "Escape") cancelEdit();
              }}
              className="flex-1 bg-navy-800 border border-gold/50 text-white text-sm rounded-md px-3 py-1.5 outline-none focus:border-gold focus:ring-1 focus:ring-gold/30"
            />
            <button
              onClick={() => saveEdit(fieldName)}
              className="p-1.5 rounded-md bg-green-500/20 text-green-400 hover:bg-green-500/30 transition-colors"
              title="Save"
            >
              <Check className="h-4 w-4" />
            </button>
            <button
              onClick={cancelEdit}
              className="p-1.5 rounded-md bg-red-500/20 text-red-400 hover:bg-red-500/30 transition-colors"
              title="Cancel"
            >
              <X className="h-4 w-4" />
            </button>
          </div>
        ) : (
          <p className="text-sm font-medium text-white mb-1">
            {state?.action === "edit" ? state.editedValue || field.value : field.value}
          </p>
        )}

        {field.source_text && (
          <p className="text-xs text-slate-500 italic line-clamp-2 mb-3">
            &ldquo;{field.source_text}&rdquo;
            {field.bbox && (
              <span className="not-italic text-gold/60 ml-1">[Page {field.bbox.page}]</span>
            )}
          </p>
        )}

        {/* Action buttons */}
        {!state?.action && !isCurrentlyEditing && (
          <div className="flex items-center gap-2">
            <button onClick={(e) => { e.stopPropagation(); handleFieldAction(fieldName, "approve"); }} className="btn-approve">
              <CheckCircle2 className="h-3 w-3 inline mr-1" /> Approve
            </button>
            <button
              onClick={(e) => {
                e.stopPropagation();
                startEditing(fieldName, field.value);
              }}
              className="btn-edit"
            >
              <Pencil className="h-3 w-3 inline mr-1" /> Edit
            </button>
            <button onClick={(e) => { e.stopPropagation(); handleFieldAction(fieldName, "reject"); }} className="btn-reject">
              <XCircle className="h-3 w-3 inline mr-1" /> Reject
            </button>
          </div>
        )}

        {state?.action && !isCurrentlyEditing && (
          <button
            onClick={(e) => {
              e.stopPropagation();
              setFieldStates((prev) => ({ ...prev, [fieldName]: { action: null, editedValue: "" } }));
            }}
            className="text-xs text-slate-500 hover:text-slate-300 underline"
          >
            Undo
          </button>
        )}
      </div>
    );
  };

  return (
    <div className="min-h-screen bg-navy-950">
      <Navbar />

      {/* Progress Bar */}
      <div className="sticky top-16 z-40 border-b border-slate-800 bg-navy-900/95 backdrop-blur-xl px-6 py-3">
        <div className="mx-auto max-w-[1440px] flex items-center gap-4">
          <button onClick={() => router.push("/review-queue")} className="text-slate-400 hover:text-white">
            <ArrowLeft className="h-5 w-5" />
          </button>
          <div className="flex-1">
            <div className="flex items-center justify-between mb-1">
              <span className="text-sm font-medium text-slate-200">
                {extracted.case_number?.value || caseData.pdf_filename}
              </span>
              <span className="text-xs text-slate-400">
                {decidedFields}/{totalFields} fields reviewed ({progress}%)
              </span>
            </div>
            <div className="h-1.5 w-full overflow-hidden rounded-full bg-slate-800">
              <div
                className="h-full rounded-full bg-gold transition-all duration-300"
                style={{ width: `${progress}%` }}
              />
            </div>
          </div>
          <button
            onClick={() => setShowSubmitModal(true)}
            disabled={progress < 100}
            className="btn-primary flex items-center gap-2 text-sm"
          >
            <Send className="h-4 w-4" />
            Submit Review
          </button>
        </div>
      </div>

      {/* Split Screen */}
      <div className="split-screen">
        {/* Left Pane — PDF Viewer */}
        <div className="split-pane relative">
          <div className="sticky top-0 z-10 flex items-center gap-2 border-b border-slate-800 bg-navy-900/95 backdrop-blur-xl px-4 py-2">
            <FileText className="h-4 w-4 text-gold" />
            <span className="text-sm font-medium text-slate-300">
              {caseData.pdf_filename}
            </span>
            <span className="text-xs text-slate-500">
              ({caseData.pdf_type} • {caseData.total_pages} pages)
            </span>
          </div>
          <div className="relative h-[calc(100vh-140px)]">
            <iframe
              ref={(el) => {
                iframeRef.current = el;
                if (el && !pdfBaseUrl.current && caseData.pdf_storage_path) {
                  pdfBaseUrl.current = `${API_BASE_URL}/uploads/${caseData.pdf_storage_path.split(/[/\\]/).pop()}`;
                }
              }}
              src={`${API_BASE_URL}/uploads/${caseData.pdf_storage_path?.split(/[/\\]/).pop()}`}
              className="w-full h-full border-0"
              title="PDF Viewer"
            />
            {/* Active highlight banner */}
            {activeHighlight && (
              <div className="absolute top-12 left-4 right-4 flex items-center gap-2 rounded-lg bg-gold/15 border-2 border-gold/40 px-4 py-2.5 animate-fade-in shadow-lg shadow-gold/5">
                <Eye className="h-4 w-4 text-gold shrink-0" />
                <span className="text-sm font-medium text-gold">
                  Source text on Page {activeHighlight.page}
                </span>
                <span className="text-xs text-gold/60">
                  — viewing this page
                </span>
                <button
                  onClick={() => { setActiveHighlight(null); setSelectedField(null); }}
                  className="ml-auto text-gold/60 hover:text-gold transition-colors"
                >
                  <XCircle className="h-4 w-4" />
                </button>
              </div>
            )}
          </div>
        </div>

        {/* Right Pane — Extracted Fields */}
        <div className="split-pane">
          <div className="sticky top-0 z-10 flex items-center justify-between border-b border-slate-800 bg-navy-900/95 backdrop-blur-xl px-4 py-2">
            <span className="text-sm font-medium text-slate-300 flex items-center gap-2">
              <Gauge className="h-4 w-4 text-gold" />
              AI Extraction — v{caseData.prompt_version}
            </span>
            <span className={`text-sm font-mono font-bold ${getConfidenceColor(caseData.overall_confidence)}`}>
              {Math.round(caseData.overall_confidence * 100)}% overall
            </span>
          </div>

          <div className="p-4 space-y-4 pb-20">
            {/* Section: Case Details */}
            <div>
              <button
                onClick={() => toggleSection("details")}
                className="flex items-center justify-between w-full text-left mb-3"
              >
                <span className="text-xs font-bold text-gold uppercase tracking-wider">Case Details</span>
                {expandedSections.details ? <ChevronUp className="h-4 w-4 text-slate-500" /> : <ChevronDown className="h-4 w-4 text-slate-500" />}
              </button>
              {expandedSections.details && (
                <div className="space-y-2">
                  {renderFieldCard("case_number", "Case Number", extracted.case_number)}
                  {renderFieldCard("case_title", "Case Title", extracted.case_title)}
                  {renderFieldCard("court", "Court", extracted.court)}
                  {renderFieldCard("date_of_order", "Date of Order", extracted.date_of_order)}
                </div>
              )}
            </div>

            {/* Section: Parties */}
            <div>
              <button
                onClick={() => toggleSection("parties")}
                className="flex items-center justify-between w-full text-left mb-3"
              >
                <span className="text-xs font-bold text-gold uppercase tracking-wider">Parties</span>
                {expandedSections.parties ? <ChevronUp className="h-4 w-4 text-slate-500" /> : <ChevronDown className="h-4 w-4 text-slate-500" />}
              </button>
              {expandedSections.parties && (
                <div className="space-y-2">
                  {renderFieldCard("parties.petitioner", "Petitioner", extracted.parties?.petitioner)}
                  {renderFieldCard("parties.respondent", "Respondent", extracted.parties?.respondent)}
                </div>
              )}
            </div>

            {/* Section: Key Directions */}
            <div>
              <button
                onClick={() => toggleSection("directions")}
                className="flex items-center justify-between w-full text-left mb-3"
              >
                <span className="text-xs font-bold text-gold uppercase tracking-wider">
                  Key Directions ({extracted.key_directions?.length || 0})
                </span>
                {expandedSections.directions ? <ChevronUp className="h-4 w-4 text-slate-500" /> : <ChevronDown className="h-4 w-4 text-slate-500" />}
              </button>
              {expandedSections.directions && extracted.key_directions?.map((dir, i) => {
                const fieldName = `key_directions.${i}`;
                const state = fieldStates[fieldName];
                const isSelected = selectedField === fieldName;
                return (
                  <div
                    key={i}
                    className={`rounded-lg border-2 p-3 mb-2 cursor-pointer transition-all ${
                      isSelected
                        ? "field-card-selected border-gold bg-gold/10 shadow-[0_0_15px_rgba(212,175,55,0.15)]"
                        : state?.action
                          ? "border-slate-800/50 bg-slate-800/20"
                          : "border-slate-800 hover:border-slate-600"
                    }`}
                    onClick={() => handleFieldSelect(fieldName, dir)}
                  >
                    <div className="flex items-start justify-between mb-2">
                      <span className={`text-xs font-semibold px-2 py-0.5 rounded ${
                        dir.action_type === "COMPLIANCE" ? "bg-blue-500/10 text-blue-400" :
                        dir.action_type === "APPEAL" ? "bg-amber-500/10 text-amber-400" :
                        "bg-slate-500/10 text-slate-400"
                      }`}>
                        {dir.action_type}
                      </span>
                      {getActionBadge(state?.action || null)}
                    </div>
                    <p className="text-sm text-white mb-1">{dir.direction}</p>
                    <div className="flex items-center gap-3 text-xs text-slate-500 mb-3">
                      <span>Dept: {dir.responsible_dept}</span>
                      {dir.explicit_deadline && <span>Deadline: {dir.explicit_deadline}</span>}
                      <span className={getConfidenceColor(dir.confidence)}>
                        {Math.round(dir.confidence * 100)}%
                      </span>
                      {dir.bbox && (
                        <span className="text-gold/60">[Page {dir.bbox.page}]</span>
                      )}
                    </div>
                    {!state?.action && (
                      <div className="flex items-center gap-2">
                        <button onClick={(e) => { e.stopPropagation(); handleFieldAction(fieldName, "approve"); }} className="btn-approve">Approve</button>
                        <button onClick={(e) => { e.stopPropagation(); handleFieldAction(fieldName, "reject"); }} className="btn-reject">Reject</button>
                      </div>
                    )}
                    {state?.action && (
                      <button
                        onClick={(e) => { e.stopPropagation(); setFieldStates((prev) => ({ ...prev, [fieldName]: { action: null, editedValue: "" } })); }}
                        className="text-xs text-slate-500 hover:text-slate-300 underline"
                      >
                        Undo
                      </button>
                    )}
                  </div>
                );
              })}
            </div>

            {/* Section: Deadlines */}
            <div>
              <button
                onClick={() => toggleSection("deadlines")}
                className="flex items-center justify-between w-full text-left mb-3"
              >
                <span className="text-xs font-bold text-gold uppercase tracking-wider">Appeal Deadline</span>
                {expandedSections.deadlines ? <ChevronUp className="h-4 w-4 text-slate-500" /> : <ChevronDown className="h-4 w-4 text-slate-500" />}
              </button>
              {expandedSections.deadlines && (
                <div className="glass-card rounded-lg p-4">
                  <div className="flex items-center gap-3 mb-2">
                    <div className={`traffic-light ${
                      extracted.urgency_flag === "urgent" ? "red" :
                      extracted.urgency_flag === "watch" ? "amber" : "green"
                    }`} />
                    <span className="text-sm font-semibold text-white">
                      {extracted.appeal_deadline || "Not calculated"}
                    </span>
                    <span className={`text-xs font-bold uppercase ${
                      extracted.urgency_flag === "urgent" ? "text-red-400" :
                      extracted.urgency_flag === "watch" ? "text-amber-400" : "text-green-400"
                    }`}>
                      {extracted.urgency_flag}
                    </span>
                  </div>
                  <p className="text-xs text-slate-400">
                    {extracted.appeal_limitation_days} days limitation period from date of order
                  </p>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Submit Modal */}
      {showSubmitModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center">
          <div className="absolute inset-0 bg-black/60 backdrop-blur-sm" onClick={() => setShowSubmitModal(false)} />
          <div className="relative glass-card rounded-2xl p-8 max-w-md w-full mx-4 animate-slide-up">
            <h3 className="text-lg font-bold text-white mb-4">Submit Verification</h3>
            <p className="text-sm text-slate-400 mb-4">
              This will promote the case to the verified records schema. Dashboard viewers will see this data.
            </p>
            <div className="mb-4">
              <label className="block text-sm font-medium text-slate-300 mb-2">Reviewer Notes (optional)</label>
              <textarea
                value={reviewerNotes}
                onChange={(e) => setReviewerNotes(e.target.value)}
                className="input-field h-24 resize-none"
                placeholder="e.g., Sent to Law Department for review"
              />
            </div>
            <div className="flex items-center gap-3 justify-end">
              <button onClick={() => setShowSubmitModal(false)} className="btn-secondary">Cancel</button>
              <button
                onClick={handleSubmit}
                disabled={isSubmitting}
                className="btn-primary flex items-center gap-2"
              >
                {isSubmitting ? (
                  <Loader2 className="h-4 w-4 animate-spin" />
                ) : (
                  <Save className="h-4 w-4" />
                )}
                Confirm & Submit
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
