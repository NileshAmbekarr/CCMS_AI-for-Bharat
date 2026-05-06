/**
 * JudgeAI CCMS — Review Queue Page
 * Lists cases awaiting human verification, sorted by urgency.
 */

"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import Navbar from "@/components/Navbar";
import { useAuth } from "@/lib/auth";
import api from "@/lib/api";
import type { QueueItem } from "@/lib/types";
import {
  FileSearch,
  Clock,
  AlertTriangle,
  CheckCircle2,
  ArrowRight,
  RefreshCw,
  Gauge,
} from "lucide-react";

export default function ReviewQueuePage() {
  const { user } = useAuth();
  const [cases, setCases] = useState<QueueItem[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchQueue = async () => {
    setIsLoading(true);
    setError("");
    try {
      const res = await api.get("/api/verify/queue");
      setCases(res.data.cases || []);
    } catch (err: unknown) {
      const axiosError = err as { response?: { data?: { detail?: string } } };
      setError(axiosError.response?.data?.detail || "Failed to load review queue");
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchQueue();
  }, []);

  const getUrgencyBadge = (urgency: string) => {
    const config = {
      urgent: { class: "badge-urgent", icon: AlertTriangle, label: "URGENT" },
      watch: { class: "badge-watch", icon: Clock, label: "WATCH" },
      normal: { class: "badge-normal", icon: CheckCircle2, label: "NORMAL" },
    }[urgency] || { class: "badge-normal", icon: CheckCircle2, label: urgency };

    return (
      <span className={`inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-xs font-semibold ${config.class}`}>
        <config.icon className="h-3 w-3" />
        {config.label}
      </span>
    );
  };

  const getConfidenceColor = (conf: number | null) => {
    if (!conf) return "text-slate-500";
    if (conf >= 0.85) return "confidence-high";
    if (conf >= 0.6) return "confidence-medium";
    return "confidence-low";
  };

  if (!user) return null;

  return (
    <div className="min-h-screen bg-navy-950">
      <Navbar />
      <main className="mx-auto max-w-5xl px-6 py-8">
        {/* Header */}
        <div className="mb-8 flex items-center justify-between animate-fade-in">
          <div>
            <h1 className="text-2xl font-bold text-white flex items-center gap-3">
              <FileSearch className="h-7 w-7 text-gold" />
              Review Queue
            </h1>
            <p className="mt-1 text-sm text-slate-400">
              {cases.length} cases awaiting human verification
            </p>
          </div>
          <button
            onClick={fetchQueue}
            disabled={isLoading}
            className="btn-secondary flex items-center gap-2"
          >
            <RefreshCw className={`h-4 w-4 ${isLoading ? "animate-spin" : ""}`} />
            Refresh
          </button>
        </div>

        {/* Error */}
        {error && (
          <div className="mb-6 rounded-lg border border-red-500/30 bg-red-500/10 px-4 py-3">
            <p className="text-sm text-red-300">{error}</p>
          </div>
        )}

        {/* Loading Skeletons */}
        {isLoading && (
          <div className="space-y-3">
            {[1, 2, 3].map((i) => (
              <div key={i} className="glass-card rounded-xl p-5">
                <div className="flex items-center gap-4">
                  <div className="skeleton h-12 w-12 rounded-lg" />
                  <div className="flex-1 space-y-2">
                    <div className="skeleton h-4 w-48" />
                    <div className="skeleton h-3 w-32" />
                  </div>
                  <div className="skeleton h-8 w-20 rounded-full" />
                </div>
              </div>
            ))}
          </div>
        )}

        {/* Empty State */}
        {!isLoading && cases.length === 0 && (
          <div className="flex flex-col items-center justify-center py-20 animate-fade-in">
            <div className="flex h-16 w-16 items-center justify-center rounded-2xl bg-slate-800 mb-4">
              <CheckCircle2 className="h-8 w-8 text-green-400" />
            </div>
            <h3 className="text-lg font-semibold text-slate-200">All caught up!</h3>
            <p className="mt-1 text-sm text-slate-400">No cases pending review</p>
          </div>
        )}

        {/* Case List */}
        {!isLoading && cases.length > 0 && (
          <div className="space-y-3 stagger-children">
            {cases.map((caseItem) => (
              <Link
                key={caseItem.case_id}
                href={`/verify/${caseItem.case_id}`}
                className="glass-card flex items-center gap-5 rounded-xl p-5 group transition-all duration-200 hover:border-gold/30"
              >
                {/* Traffic Light */}
                <div className={`traffic-light ${
                  caseItem.urgency === "urgent" ? "red" :
                  caseItem.urgency === "watch" ? "amber" : "green"
                }`} />

                {/* Case Info */}
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-3">
                    <h3 className="text-base font-semibold text-white truncate">
                      {caseItem.case_number || caseItem.pdf_filename}
                    </h3>
                    {getUrgencyBadge(caseItem.urgency)}
                  </div>
                  <div className="mt-1.5 flex items-center gap-4 text-xs text-slate-400">
                    <span>{caseItem.pdf_filename}</span>
                    <span>•</span>
                    <span>{caseItem.total_pages} pages</span>
                    <span>•</span>
                    <span>Uploaded {new Date(caseItem.uploaded_at).toLocaleDateString()}</span>
                  </div>
                </div>

                {/* Confidence */}
                {caseItem.overall_confidence !== null && (
                  <div className="flex items-center gap-2 shrink-0">
                    <Gauge className="h-4 w-4 text-slate-500" />
                    <span className={`text-sm font-mono font-semibold ${getConfidenceColor(caseItem.overall_confidence)}`}>
                      {Math.round(caseItem.overall_confidence * 100)}%
                    </span>
                  </div>
                )}

                {/* Appeal Deadline */}
                {caseItem.appeal_deadline && (
                  <div className="shrink-0 text-right">
                    <p className="text-xs text-slate-500">Appeal Deadline</p>
                    <p className="text-sm font-medium text-slate-300">
                      {new Date(caseItem.appeal_deadline).toLocaleDateString("en-IN")}
                    </p>
                  </div>
                )}

                {/* Arrow */}
                <ArrowRight className="h-5 w-5 text-slate-600 transition-transform group-hover:translate-x-1 group-hover:text-gold" />
              </Link>
            ))}
          </div>
        )}
      </main>
    </div>
  );
}
