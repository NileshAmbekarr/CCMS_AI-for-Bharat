/**
 * JudgeAI CCMS — Root page (redirect to login or role-appropriate page)
 */

"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/lib/auth";

export default function Home() {
  const { user, isLoading } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (isLoading) return;

    if (!user) {
      router.push("/login");
    } else {
      switch (user.role) {
        case "UPLOADER":
          router.push("/upload");
          break;
        case "REVIEWER":
          router.push("/review-queue");
          break;
        case "VIEWER":
          router.push("/dashboard");
          break;
      }
    }
  }, [user, isLoading, router]);

  return (
    <div className="flex h-screen items-center justify-center bg-navy-950">
      <div className="flex flex-col items-center gap-4">
        <div className="h-8 w-8 animate-spin rounded-full border-2 border-gold border-t-transparent" />
        <span className="text-sm text-slate-500">Loading JudgeAI...</span>
      </div>
    </div>
  );
}
