/**
 * JudgeAI CCMS — Navigation Bar Component
 * Role-aware navigation with government branding.
 */

"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useAuth } from "@/lib/auth";
import {
  Upload,
  ClipboardCheck,
  LayoutDashboard,
  LogOut,
  Scale,
  Shield,
  FileSearch,
} from "lucide-react";

export default function Navbar() {
  const { user, logout, hasRole } = useAuth();
  const pathname = usePathname();

  if (!user) return null;

  const navItems = [
    ...(hasRole(["UPLOADER", "REVIEWER"])
      ? [{ href: "/upload", label: "Upload", icon: Upload }]
      : []),
    ...(hasRole(["REVIEWER"])
      ? [
          { href: "/review-queue", label: "Review Queue", icon: FileSearch },
        ]
      : []),
    ...(hasRole(["VIEWER", "REVIEWER"])
      ? [{ href: "/dashboard", label: "Dashboard", icon: LayoutDashboard }]
      : []),
  ];

  const roleColors: Record<string, string> = {
    UPLOADER: "text-blue-400",
    REVIEWER: "text-amber-400",
    VIEWER: "text-emerald-400",
  };

  return (
    <nav className="sticky top-0 z-50 border-b border-slate-700/50 bg-navy-900/95 backdrop-blur-xl">
      <div className="mx-auto flex h-16 max-w-[1440px] items-center justify-between px-6">
        {/* Logo & Brand */}
        <Link href="/" className="flex items-center gap-3 group">
          <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-gradient-to-br from-gold-dark to-gold shadow-lg shadow-gold/10">
            <Scale className="h-5 w-5 text-navy-950" />
          </div>
          <div className="flex flex-col">
            <span className="text-base font-bold tracking-tight text-white">
              Judge<span className="text-gold">AI</span>
            </span>
            <span className="text-[0.625rem] font-medium tracking-widest text-slate-500 uppercase">
              CCMS
            </span>
          </div>
        </Link>

        {/* Navigation Links */}
        <div className="flex items-center gap-1">
          {navItems.map((item) => {
            const isActive = pathname.startsWith(item.href);
            return (
              <Link
                key={item.href}
                href={item.href}
                className={`flex items-center gap-2 rounded-lg px-4 py-2 text-sm font-medium transition-all duration-200 ${
                  isActive
                    ? "bg-gold/10 text-gold border border-gold/20"
                    : "text-slate-400 hover:text-slate-200 hover:bg-slate-800/50"
                }`}
              >
                <item.icon className="h-4 w-4" />
                {item.label}
              </Link>
            );
          })}
        </div>

        {/* User Info */}
        <div className="flex items-center gap-4">
          <div className="flex flex-col items-end">
            <span className="text-sm font-medium text-slate-300">
              {user.full_name}
            </span>
            <div className="flex items-center gap-1.5">
              <Shield className="h-3 w-3 text-slate-500" />
              <span
                className={`text-xs font-semibold tracking-wide ${
                  roleColors[user.role] || "text-slate-400"
                }`}
              >
                {user.role}
              </span>
            </div>
          </div>
          <button
            onClick={logout}
            className="flex h-9 w-9 items-center justify-center rounded-lg text-slate-500 transition-colors hover:bg-red-500/10 hover:text-red-400"
            title="Sign out"
          >
            <LogOut className="h-4 w-4" />
          </button>
        </div>
      </div>
    </nav>
  );
}
