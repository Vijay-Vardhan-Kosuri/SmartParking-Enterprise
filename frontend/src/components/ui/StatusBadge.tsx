import React from "react";

const STATUS_STYLES: Record<string, string> = {
  AVAILABLE: "bg-emerald-500/15 text-emerald-300 border-emerald-500/30",
  CONFIRMED: "bg-emerald-500/15 text-emerald-300 border-emerald-500/30",
  SUCCEEDED: "bg-emerald-500/15 text-emerald-300 border-emerald-500/30",
  ACTIVE: "bg-cyan-500/15 text-cyan-300 border-cyan-500/30",
  RESERVED: "bg-amber-500/15 text-amber-300 border-amber-500/30",
  PENDING_PAYMENT: "bg-amber-500/15 text-amber-300 border-amber-500/30",
  PENDING: "bg-amber-500/15 text-amber-300 border-amber-500/30",
  OCCUPIED: "bg-indigo-500/15 text-indigo-300 border-indigo-500/30",
  COMPLETED: "bg-slate-700/50 text-slate-300 border-slate-600",
  CANCELLED: "bg-rose-500/15 text-rose-300 border-rose-500/30",
  FAILED: "bg-rose-500/15 text-rose-300 border-rose-500/30",
  FLAGGED: "bg-rose-500/15 text-rose-300 border-rose-500/30",
  MAINTENANCE: "bg-orange-500/15 text-orange-300 border-orange-500/30",
  DAMAGED: "bg-rose-500/15 text-rose-300 border-rose-500/30",
  REFUNDED: "bg-purple-500/15 text-purple-300 border-purple-500/30",
};

export const StatusBadge: React.FC<{ status: string }> = ({ status }) => {
  const style = STATUS_STYLES[status] || "bg-slate-800 text-slate-300 border-slate-700";
  return (
    <span className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-medium ${style}`}>
      {status.replace(/_/g, " ")}
    </span>
  );
};
