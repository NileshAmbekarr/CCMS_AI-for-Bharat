/**
 * JudgeAI CCMS — Dashboard Page
 * Displays ONLY verified records with urgency flags and department filters.
 */

"use client";

import { useState, useEffect } from "react";
import Navbar from "@/components/Navbar";
import { useAuth } from "@/lib/auth";
import api from "@/lib/api";
import type { DashboardCase, DashboardSummary } from "@/lib/types";
import {
  LayoutDashboard,
  AlertTriangle,
  Clock,
  CheckCircle2,
  Shield,
  Building2,
  Calendar,
  Filter,
  ChevronRight,
  RefreshCw,
  TrendingUp,
  FileCheck,
  Timer,
  X,
} from "lucide-react";

export default function DashboardPage() {
  const { user } = useAuth();
  const [cases, setCases] = useState<DashboardCase[]>([]);
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [selectedDept, setSelectedDept] = useState<string>("");
  const [selectedUrgency, setSelectedUrgency] = useState<string>("");
  const [selectedCase, setSelectedCase] = useState<DashboardCase | null>(null);

  const fetchData = async () => {
    setIsLoading(true);
    try {
      const params = new URLSearchParams();
      if (selectedDept) params.append("department", selectedDept);
      if (selectedUrgency) params.append("urgency", selectedUrgency);

      const [casesRes, summaryRes] = await Promise.all([
        api.get(`/api/dashboard/cases?${params}`),
        api.get("/api/dashboard/summary"),
      ]);
      setCases(casesRes.data.cases || []);
      setSummary(summaryRes.data);
    } catch {
      // Handle error silently for dashboard
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, [selectedDept, selectedUrgency]);

  const getUrgencyConfig = (urgency: string) => ({
    urgent: { bg: "bg-red-500/10", border: "border-red-500/30", text: "text-red-400", icon: AlertTriangle, label: "URGENT" },
    watch: { bg: "bg-amber-500/10", border: "border-amber-500/30", text: "text-amber-400", icon: Clock, label: "WATCH" },
    normal: { bg: "bg-green-500/10", border: "border-green-500/30", text: "text-green-400", icon: CheckCircle2, label: "NORMAL" },
  }[urgency] || { bg: "bg-slate-500/10", border: "border-slate-500/30", text: "text-slate-400", icon: Shield, label: urgency });

  if (!user) return null;

  return (
    <div className="min-h-screen bg-navy-950">
      <Navbar />
      <main className="mx-auto max-w-7xl px-6 py-8">
        {/* Header */}
        <div className="mb-8 flex items-center justify-between animate-fade-in">
          <div>
            <h1 className="text-2xl font-bold text-white flex items-center gap-3">
              <LayoutDashboard className="h-7 w-7 text-gold" />
              Compliance Dashboard
            </h1>
            <p className="mt-1 text-sm text-slate-400">
              Verified court orders and action plans • {summary?.last_updated ? `Updated ${new Date(summary.last_updated).toLocaleTimeString()}` : ""}
            </p>
          </div>
          <button onClick={fetchData} disabled={isLoading} className="btn-secondary flex items-center gap-2">
            <RefreshCw className={`h-4 w-4 ${isLoading ? "animate-spin" : ""}`} />
            Refresh
          </button>
        </div>

        {/* Summary Stats */}
        {summary && (
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8 stagger-children">
            <div className="glass-card rounded-xl p-5">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-xs font-medium text-slate-500 uppercase tracking-wider">Total Verified</p>
                  <p className="mt-2 text-3xl font-bold text-white">{summary.total_verified}</p>
                </div>
                <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-gold/10">
                  <FileCheck className="h-6 w-6 text-gold" />
                </div>
              </div>
            </div>

            <div className="glass-card rounded-xl p-5 border-red-500/20">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-xs font-medium text-slate-500 uppercase tracking-wider">Urgent Cases</p>
                  <p className="mt-2 text-3xl font-bold text-red-400">{summary.urgent}</p>
                </div>
                <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-red-500/10">
                  <AlertTriangle className="h-6 w-6 text-red-400" />
                </div>
              </div>
            </div>

            <div className="glass-card rounded-xl p-5">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-xs font-medium text-slate-500 uppercase tracking-wider">Due This Week</p>
                  <p className="mt-2 text-3xl font-bold text-amber-400">{summary.due_this_week}</p>
                </div>
                <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-amber-500/10">
                  <Timer className="h-6 w-6 text-amber-400" />
                </div>
              </div>
            </div>

            <div className="glass-card rounded-xl p-5">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-xs font-medium text-slate-500 uppercase tracking-wider">Pending Review</p>
                  <p className="mt-2 text-3xl font-bold text-blue-400">{summary.pending_review}</p>
                </div>
                <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-blue-500/10">
                  <TrendingUp className="h-6 w-6 text-blue-400" />
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Filters */}
        <div className="mb-6 flex items-center gap-3 animate-fade-in">
          <Filter className="h-4 w-4 text-slate-500" />
          <select
            value={selectedDept}
            onChange={(e) => setSelectedDept(e.target.value)}
            className="input-field max-w-xs text-sm"
          >
            <option value="">All Departments</option>
            {summary?.departments && Object.keys(summary.departments).map((dept) => (
              <option key={dept} value={dept}>{dept} ({summary.departments[dept]})</option>
            ))}
          </select>
          <select
            value={selectedUrgency}
            onChange={(e) => setSelectedUrgency(e.target.value)}
            className="input-field max-w-[180px] text-sm"
          >
            <option value="">All Urgency</option>
            <option value="urgent">🔴 Urgent</option>
            <option value="watch">🟡 Watch</option>
            <option value="normal">🟢 Normal</option>
          </select>
          {(selectedDept || selectedUrgency) && (
            <button
              onClick={() => { setSelectedDept(""); setSelectedUrgency(""); }}
              className="text-xs text-slate-400 hover:text-white"
            >
              Clear filters
            </button>
          )}
        </div>

        {/* Cases Grid */}
        {isLoading ? (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {[1, 2, 3, 4].map((i) => (
              <div key={i} className="glass-card rounded-xl p-5">
                <div className="space-y-3">
                  <div className="skeleton h-5 w-48" />
                  <div className="skeleton h-4 w-full" />
                  <div className="skeleton h-4 w-32" />
                </div>
              </div>
            ))}
          </div>
        ) : cases.length === 0 ? (
          <div className="flex flex-col items-center justify-center py-20">
            <div className="flex h-16 w-16 items-center justify-center rounded-2xl bg-slate-800 mb-4">
              <FileCheck className="h-8 w-8 text-slate-500" />
            </div>
            <h3 className="text-lg font-semibold text-slate-200">No verified cases yet</h3>
            <p className="mt-1 text-sm text-slate-400">
              Verified cases will appear here after review
            </p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 stagger-children">
            {cases.map((c) => {
              const urgencyConfig = getUrgencyConfig(c.urgency_flag);
              return (
                <button
                  key={c.record_id}
                  onClick={() => setSelectedCase(c)}
                  className="glass-card rounded-xl p-5 text-left group transition-all hover:border-gold/20"
                >
                  <div className="flex items-start justify-between mb-3">
                    <div className="flex items-center gap-2">
                      <div className={`traffic-light ${
                        c.urgency_flag === "urgent" ? "red" : c.urgency_flag === "watch" ? "amber" : "green"
                      }`} />
                      <h3 className="text-sm font-bold text-white">{c.case_number}</h3>
                    </div>
                    <span className={`inline-flex items-center gap-1 rounded-full px-2.5 py-0.5 text-xs font-semibold ${urgencyConfig.bg} ${urgencyConfig.border} ${urgencyConfig.text} border`}>
                      <urgencyConfig.icon className="h-3 w-3" />
                      {urgencyConfig.label}
                    </span>
                  </div>

                  <p className="text-sm text-slate-300 line-clamp-1 mb-3">{c.case_title}</p>

                  <div className="flex items-center gap-4 text-xs text-slate-500">
                    <span className="flex items-center gap-1">
                      <Building2 className="h-3 w-3" />
                      {c.responsible_department}
                    </span>
                    <span className="flex items-center gap-1">
                      <Calendar className="h-3 w-3" />
                      {c.appeal_deadline ? new Date(c.appeal_deadline).toLocaleDateString("en-IN") : "N/A"}
                    </span>
                    {c.days_remaining !== null && (
                      <span className={`font-semibold ${
                        c.days_remaining <= 15 ? "text-red-400" : c.days_remaining <= 30 ? "text-amber-400" : "text-green-400"
                      }`}>
                        {c.days_remaining}d remaining
                      </span>
                    )}
                  </div>

                  <ChevronRight className="absolute right-4 top-1/2 -translate-y-1/2 h-4 w-4 text-slate-700 transition-transform group-hover:translate-x-1 group-hover:text-gold opacity-0 group-hover:opacity-100" />
                </button>
              );
            })}
          </div>
        )}

        {/* Detail Drawer */}
        {selectedCase && (
          <div className="fixed inset-0 z-50 flex justify-end">
            <div className="absolute inset-0 bg-black/50 backdrop-blur-sm" onClick={() => setSelectedCase(null)} />
            <div className="relative w-full max-w-lg bg-navy-900 border-l border-slate-700/50 overflow-y-auto animate-slide-up">
              <div className="sticky top-0 flex items-center justify-between p-6 bg-navy-900/95 backdrop-blur-xl border-b border-slate-800">
                <h2 className="text-lg font-bold text-white">Case Detail</h2>
                <button onClick={() => setSelectedCase(null)} className="text-slate-500 hover:text-white">
                  <X className="h-5 w-5" />
                </button>
              </div>
              <div className="p-6 space-y-6">
                <div>
                  <h3 className="text-xl font-bold text-white">{selectedCase.case_number}</h3>
                  <p className="mt-1 text-sm text-slate-400">{selectedCase.case_title}</p>
                </div>

                <div className="grid grid-cols-2 gap-4">
                  {[
                    { label: "Court", value: selectedCase.court },
                    { label: "Date of Order", value: selectedCase.date_of_order },
                    { label: "Department", value: selectedCase.responsible_department },
                    { label: "Action Type", value: selectedCase.action_type?.toUpperCase() },
                    { label: "Appeal Deadline", value: selectedCase.appeal_deadline },
                    { label: "Days Remaining", value: selectedCase.days_remaining?.toString() },
                  ].map((item) => (
                    <div key={item.label}>
                      <p className="text-xs font-medium text-slate-500 uppercase tracking-wider">{item.label}</p>
                      <p className="mt-1 text-sm font-medium text-slate-200">{item.value || "N/A"}</p>
                    </div>
                  ))}
                </div>

                <div>
                  <p className="text-xs font-medium text-slate-500 uppercase tracking-wider mb-3">Petitioner</p>
                  <p className="text-sm text-slate-300">{selectedCase.parties_petitioner}</p>
                </div>
                <div>
                  <p className="text-xs font-medium text-slate-500 uppercase tracking-wider mb-3">Respondent</p>
                  <p className="text-sm text-slate-300">{selectedCase.parties_respondent}</p>
                </div>

                <div>
                  <p className="text-xs font-medium text-slate-500 uppercase tracking-wider mb-3">Key Directions</p>
                  <div className="space-y-3">
                    {selectedCase.key_directions?.map((dir, i) => (
                      <div key={i} className="glass-card rounded-lg p-4">
                        <p className="text-sm text-slate-200">{dir.direction}</p>
                        <div className="mt-2 flex items-center gap-3 text-xs text-slate-500">
                          <span className="font-semibold text-gold">{dir.action_type}</span>
                          {dir.responsible_dept && <span>→ {dir.responsible_dept}</span>}
                          {dir.explicit_deadline && <span>Due: {dir.explicit_deadline}</span>}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>

                {selectedCase.reviewer_notes && (
                  <div>
                    <p className="text-xs font-medium text-slate-500 uppercase tracking-wider mb-2">Reviewer Notes</p>
                    <p className="text-sm text-slate-300 italic">{selectedCase.reviewer_notes}</p>
                  </div>
                )}
              </div>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
