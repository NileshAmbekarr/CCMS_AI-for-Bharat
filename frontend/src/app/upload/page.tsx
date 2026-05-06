/**
 * JudgeAI CCMS — Upload Page
 * Drag-and-drop PDF upload with real-time processing status.
 */

"use client";

import { useState, useCallback, useRef, useEffect } from "react";
import Navbar from "@/components/Navbar";
import { useAuth } from "@/lib/auth";
import api from "@/lib/api";
import type { UploadResponse, StatusResponse } from "@/lib/types";
import {
  Upload,
  FileText,
  CheckCircle2,
  XCircle,
  Loader2,
  CloudUpload,
  AlertTriangle,
} from "lucide-react";

interface UploadJob {
  id: string;
  filename: string;
  status: string;
  progress: number;
  error?: string;
  pdfType?: string;
  totalPages?: number;
}

export default function UploadPage() {
  const { user } = useAuth();
  const [isDragging, setIsDragging] = useState(false);
  const [jobs, setJobs] = useState<UploadJob[]>([]);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const pollingRef = useRef<Record<string, NodeJS.Timeout>>({});

  // Cleanup polling on unmount
  useEffect(() => {
    return () => {
      Object.values(pollingRef.current).forEach(clearInterval);
    };
  }, []);

  const pollStatus = useCallback((jobId: string) => {
    const interval = setInterval(async () => {
      try {
        const res = await api.get<StatusResponse>(`/api/intake/status/${jobId}`);
        const data = res.data;

        setJobs((prev) =>
          prev.map((j) => {
            if (j.id !== jobId) return j;

            const progressMap: Record<string, number> = {
              queued: 10,
              extracting_text: 30,
              text_extracted: 50,
              ai_processing: 70,
              extracted: 100,
              extraction_failed: 100,
            };

            return {
              ...j,
              status: data.status,
              progress: progressMap[data.status] || j.progress,
              pdfType: data.pdf_type || j.pdfType,
              totalPages: data.total_pages || j.totalPages,
              error: data.error_message || undefined,
            };
          })
        );

        // Stop polling on terminal states
        if (["extracted", "extraction_failed"].includes(data.status)) {
          clearInterval(interval);
          delete pollingRef.current[jobId];
        }
      } catch {
        // Continue polling on error
      }
    }, 2000);

    pollingRef.current[jobId] = interval;
  }, []);

  const uploadFile = useCallback(
    async (file: File) => {
      if (!file.name.toLowerCase().endsWith(".pdf")) {
        alert("Only PDF files are accepted");
        return;
      }

      const tempId = `temp-${Date.now()}`;
      setJobs((prev) => [
        {
          id: tempId,
          filename: file.name,
          status: "uploading",
          progress: 0,
        },
        ...prev,
      ]);

      try {
        const formData = new FormData();
        formData.append("file", file);

        const res = await api.post<UploadResponse>("/api/intake/upload", formData, {
          headers: { "Content-Type": "multipart/form-data" },
        });

        const jobId = res.data.job_id;

        setJobs((prev) =>
          prev.map((j) =>
            j.id === tempId
              ? { ...j, id: jobId, status: "queued", progress: 10 }
              : j
          )
        );

        pollStatus(jobId);
      } catch (err: unknown) {
        const axiosError = err as { response?: { data?: { detail?: string } } };
        setJobs((prev) =>
          prev.map((j) =>
            j.id === tempId
              ? {
                  ...j,
                  status: "upload_failed",
                  progress: 100,
                  error: axiosError.response?.data?.detail || "Upload failed",
                }
              : j
          )
        );
      }
    },
    [pollStatus]
  );

  const handleDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      setIsDragging(false);
      const files = Array.from(e.dataTransfer.files);
      files.slice(0, 5).forEach(uploadFile);
    },
    [uploadFile]
  );

  const handleFileSelect = useCallback(
    (e: React.ChangeEvent<HTMLInputElement>) => {
      const files = Array.from(e.target.files || []);
      files.slice(0, 5).forEach(uploadFile);
      e.target.value = "";
    },
    [uploadFile]
  );

  const getStatusIcon = (status: string) => {
    switch (status) {
      case "extracted":
        return <CheckCircle2 className="h-5 w-5 text-green-400" />;
      case "extraction_failed":
      case "upload_failed":
        return <XCircle className="h-5 w-5 text-red-400" />;
      default:
        return <Loader2 className="h-5 w-5 text-gold animate-spin" />;
    }
  };

  const getStatusLabel = (status: string) => {
    const labels: Record<string, string> = {
      uploading: "Uploading PDF...",
      queued: "Queued for processing",
      extracting_text: "Extracting text & bounding boxes...",
      text_extracted: "Text extraction complete",
      ai_processing: "AI analyzing judgment...",
      extracted: "Extraction complete — ready for review",
      extraction_failed: "Extraction failed",
      upload_failed: "Upload failed",
    };
    return labels[status] || status;
  };

  if (!user) return null;

  return (
    <div className="min-h-screen bg-navy-950">
      <Navbar />
      <main className="mx-auto max-w-4xl px-6 py-8">
        <div className="mb-8 animate-fade-in">
          <h1 className="text-2xl font-bold text-white">Upload Judgment PDF</h1>
          <p className="mt-1 text-sm text-slate-400">
            Upload High Court judgment PDFs for AI extraction and human verification
          </p>
        </div>

        {/* Drop Zone */}
        <div
          onDragOver={(e) => {
            e.preventDefault();
            setIsDragging(true);
          }}
          onDragLeave={() => setIsDragging(false)}
          onDrop={handleDrop}
          onClick={() => fileInputRef.current?.click()}
          className={`glass-card mb-8 flex cursor-pointer flex-col items-center justify-center gap-4 rounded-2xl border-2 border-dashed p-12 transition-all duration-300 animate-slide-up ${
            isDragging
              ? "border-gold bg-gold/5 scale-[1.01]"
              : "border-slate-700 hover:border-slate-500"
          }`}
        >
          <div
            className={`flex h-16 w-16 items-center justify-center rounded-2xl transition-colors ${
              isDragging
                ? "bg-gold/20 text-gold"
                : "bg-slate-800 text-slate-400"
            }`}
          >
            <CloudUpload className="h-8 w-8" />
          </div>
          <div className="text-center">
            <p className="text-base font-medium text-slate-200">
              {isDragging ? "Drop PDF here" : "Drag & drop judgment PDF"}
            </p>
            <p className="mt-1 text-sm text-slate-500">
              or click to browse • PDF only • up to 50MB • max 5 files
            </p>
          </div>
          <input
            ref={fileInputRef}
            type="file"
            accept=".pdf"
            multiple
            onChange={handleFileSelect}
            className="hidden"
          />
        </div>

        {/* Upload Queue */}
        {jobs.length > 0 && (
          <div className="space-y-3 animate-fade-in">
            <h2 className="text-sm font-semibold text-slate-400 uppercase tracking-wider">
              Processing Queue
            </h2>
            {jobs.map((job) => (
              <div key={job.id} className="glass-card rounded-xl p-4">
                <div className="flex items-center gap-4">
                  {getStatusIcon(job.status)}
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center justify-between">
                      <p className="text-sm font-medium text-slate-200 truncate">
                        {job.filename}
                      </p>
                      {job.pdfType && (
                        <span className="text-xs text-slate-500 ml-2 shrink-0">
                          {job.pdfType} • {job.totalPages} pages
                        </span>
                      )}
                    </div>
                    <p className="mt-1 text-xs text-slate-400">
                      {getStatusLabel(job.status)}
                    </p>
                    {job.error && (
                      <div className="mt-2 flex items-center gap-1.5 text-xs text-red-400">
                        <AlertTriangle className="h-3 w-3" />
                        {job.error}
                      </div>
                    )}
                    {/* Progress bar */}
                    <div className="mt-3 h-1.5 w-full overflow-hidden rounded-full bg-slate-800">
                      <div
                        className={`h-full rounded-full transition-all duration-500 ${
                          job.status === "extraction_failed" || job.status === "upload_failed"
                            ? "bg-red-500"
                            : job.status === "extracted"
                            ? "bg-green-500"
                            : "bg-gold"
                        }`}
                        style={{ width: `${job.progress}%` }}
                      />
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </main>
    </div>
  );
}
