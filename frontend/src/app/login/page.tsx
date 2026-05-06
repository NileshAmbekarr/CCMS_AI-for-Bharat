/**
 * JudgeAI CCMS — Login Page
 * Government-grade aesthetic with institutional authority feel.
 */

"use client";

import { useState } from "react";
import { useAuth } from "@/lib/auth";
import { Scale, AlertCircle, Eye, EyeOff, ShieldCheck } from "lucide-react";

export default function LoginPage() {
  const { login } = useAuth();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setIsLoading(true);

    try {
      await login(username, password);
    } catch (err: unknown) {
      const axiosError = err as { response?: { data?: { detail?: string } } };
      setError(axiosError.response?.data?.detail || "Authentication failed. Please try again.");
    } finally {
      setIsLoading(false);
    }
  };

  const demoUsers = [
    { username: "reviewer1", password: "review123", role: "REVIEWER", desc: "Verify AI extractions" },
    { username: "uploader1", password: "upload123", role: "UPLOADER", desc: "Upload judgment PDFs" },
    { username: "viewer1", password: "view123", role: "VIEWER", desc: "View dashboard only" },
  ];

  return (
    <div className="flex min-h-screen">
      {/* Left — Branding Panel */}
      <div className="hidden lg:flex lg:w-1/2 flex-col justify-between p-12 bg-gradient-to-br from-navy-900 via-navy-800 to-navy-700 relative overflow-hidden">
        {/* Decorative pattern */}
        <div className="absolute inset-0 opacity-[0.03]" style={{
          backgroundImage: `url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cpath d='M30 0L60 30L30 60L0 30Z' fill='%23D4AF37' fill-opacity='1'/%3E%3C/svg%3E")`,
          backgroundSize: '30px 30px',
        }} />

        <div className="relative z-10">
          <div className="flex items-center gap-4 mb-8">
            <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-gradient-to-br from-gold-dark to-gold shadow-lg shadow-gold/20">
              <Scale className="h-8 w-8 text-navy-950" />
            </div>
            <div>
              <h1 className="text-3xl font-bold text-white">
                Judge<span className="text-gold">AI</span>
              </h1>
              <p className="text-sm font-medium tracking-widest text-gold/60 uppercase">
                Court Case Monitoring System
              </p>
            </div>
          </div>
        </div>

        <div className="relative z-10 space-y-6">
          <h2 className="text-4xl font-bold text-white leading-tight">
            AI-Assisted Court<br />
            Judgment Processing
          </h2>
          <p className="text-lg text-slate-400 max-w-md leading-relaxed">
            Extract structured action plans from High Court judgment PDFs with mandatory human verification. Built for government-grade trust and accountability.
          </p>

          <div className="grid grid-cols-2 gap-4 pt-4">
            {[
              { label: "AI Extraction", value: "Amazon Nova Pro" },
              { label: "Confidence", value: "Dual-Run Scoring" },
              { label: "Verification", value: "Split-Screen UI" },
              { label: "Trust Model", value: "Human-in-Loop" },
            ].map((stat) => (
              <div key={stat.label} className="glass-card p-4">
                <p className="text-xs font-medium text-slate-500 uppercase tracking-wider">{stat.label}</p>
                <p className="text-sm font-semibold text-gold mt-1">{stat.value}</p>
              </div>
            ))}
          </div>
        </div>

        <div className="relative z-10">
          <p className="text-xs text-slate-600">
            Government of India • AI for Bharat Initiative • v1.0.0 Prototype
          </p>
        </div>
      </div>

      {/* Right — Login Form */}
      <div className="flex w-full lg:w-1/2 items-center justify-center p-8 bg-navy-950">
        <div className="w-full max-w-md space-y-8 animate-fade-in">
          {/* Mobile logo */}
          <div className="flex lg:hidden items-center gap-3 justify-center mb-6">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-gold-dark to-gold">
              <Scale className="h-6 w-6 text-navy-950" />
            </div>
            <span className="text-2xl font-bold text-white">
              Judge<span className="text-gold">AI</span>
            </span>
          </div>

          <div>
            <h2 className="text-2xl font-bold text-white">Sign in to CCMS</h2>
            <p className="mt-2 text-sm text-slate-400">
              Access the Court Case Monitoring System
            </p>
          </div>

          {error && (
            <div className="flex items-center gap-3 rounded-lg border border-red-500/30 bg-red-500/10 px-4 py-3">
              <AlertCircle className="h-5 w-5 text-red-400 shrink-0" />
              <p className="text-sm text-red-300">{error}</p>
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-5">
            <div>
              <label className="block text-sm font-medium text-slate-300 mb-2">
                Username
              </label>
              <input
                type="text"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                className="input-field"
                placeholder="Enter your username"
                required
                autoFocus
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-slate-300 mb-2">
                Password
              </label>
              <div className="relative">
                <input
                  type={showPassword ? "text" : "password"}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="input-field pr-10"
                  placeholder="Enter your password"
                  required
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-500 hover:text-slate-300"
                >
                  {showPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                </button>
              </div>
            </div>

            <button
              type="submit"
              disabled={isLoading || !username || !password}
              className="btn-primary w-full flex items-center justify-center gap-2"
            >
              {isLoading ? (
                <>
                  <div className="h-4 w-4 animate-spin rounded-full border-2 border-navy-950 border-t-transparent" />
                  Authenticating...
                </>
              ) : (
                <>
                  <ShieldCheck className="h-4 w-4" />
                  Sign In
                </>
              )}
            </button>
          </form>

          {/* Demo credentials */}
          <div className="pt-4 border-t border-slate-800">
            <p className="text-xs font-medium text-slate-500 uppercase tracking-wider mb-3">
              Demo Credentials
            </p>
            <div className="space-y-2">
              {demoUsers.map((demo) => (
                <button
                  key={demo.username}
                  onClick={() => {
                    setUsername(demo.username);
                    setPassword(demo.password);
                    setError("");
                  }}
                  className="w-full flex items-center justify-between rounded-lg border border-slate-800 bg-slate-900/30 px-4 py-2.5 text-left transition-colors hover:border-slate-700 hover:bg-slate-800/30"
                >
                  <div>
                    <span className="text-sm font-medium text-slate-300">
                      {demo.username}
                    </span>
                    <span className="text-xs text-slate-500 ml-2">
                      / {demo.password}
                    </span>
                  </div>
                  <span className={`text-xs font-semibold px-2 py-0.5 rounded ${
                    demo.role === "REVIEWER" ? "bg-amber-500/10 text-amber-400" :
                    demo.role === "UPLOADER" ? "bg-blue-500/10 text-blue-400" :
                    "bg-emerald-500/10 text-emerald-400"
                  }`}>
                    {demo.role}
                  </span>
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
