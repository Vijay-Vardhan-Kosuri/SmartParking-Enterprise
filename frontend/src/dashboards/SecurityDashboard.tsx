import React, { useEffect, useState } from "react";
import { AlertTriangle, CheckCircle2, QrCode, ShieldCheck } from "lucide-react";
import { StatCard } from "../components/ui/StatCard";
import { DataTable, type Column } from "../components/ui/DataTable";
import { StatusBadge } from "../components/ui/StatusBadge";
import { sessionApi } from "../services/endpoints";
import type { ParkingSession } from "../types";

export const SecurityDashboard: React.FC = () => {
  const [sessions, setSessions] = useState<ParkingSession[]>([]);
  const [qrInput, setQrInput] = useState("");
  const [plateInput, setPlateInput] = useState("");
  const [verifyMsg, setVerifyMsg] = useState("");

  const loadSessions = async () => {
    const res = await sessionApi.list();
    setSessions(res.data.results);
  };

  useEffect(() => {
    void loadSessions();
  }, []);

  const handleVerifyAndCheckIn = async (e: React.FormEvent) => {
    e.preventDefault();
    setVerifyMsg("");
    try {
      const res = await sessionApi.verifyQr(qrInput.trim(), "ENTRY");
      if (res.data.valid && res.data.reservation) {
        await sessionApi.checkIn(res.data.reservation.id, plateInput || "GATE-SCAN");
        setVerifyMsg(`Checked in ${res.data.reservation.booking_reference} successfully.`);
        setQrInput("");
        await loadSessions();
      }
    } catch (err: any) {
      setVerifyMsg(err?.response?.data?.message || err?.response?.data?.detail || "Verification failed.");
    }
  };

  const handleCheckOut = async (sessionId: string) => {
    await sessionApi.checkOut(sessionId);
    await loadSessions();
  };

  const handleFlag = async (sessionId: string) => {
    await sessionApi.flag(sessionId, "Flagged at security gate");
    await loadSessions();
  };

  const cols: Column<ParkingSession>[] = [
    { key: "ref", header: "Booking", render: (s) => <span className="font-mono text-xs">{s.booking_reference}</span> },
    { key: "slot", header: "Slot", render: (s) => s.slot_code },
    { key: "plate", header: "Plate", render: (s) => s.vehicle_plate_observed || "N/A" },
    { key: "status", header: "Status", render: (s) => <StatusBadge status={s.status} /> },
    {
      key: "actions",
      header: "Gate Actions",
      render: (s) => (
        <div className="flex gap-2">
          {s.status === "ACTIVE" && (
            <button
              type="button"
              onClick={() => void handleCheckOut(s.id)}
              className="rounded bg-emerald-600 px-2.5 py-1 text-xs text-white hover:bg-emerald-500"
            >
              Check Out
            </button>
          )}
          {s.status !== "FLAGGED" && s.status !== "COMPLETED" && (
            <button
              type="button"
              onClick={() => void handleFlag(s.id)}
              className="rounded border border-rose-500/40 px-2.5 py-1 text-xs text-rose-300"
            >
              Flag
            </button>
          )}
        </div>
      ),
    },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Security &amp; Gate Control</h1>
        <p className="text-sm text-slate-400">Verify QR passes, log vehicle entry/exit, and flag anomalies</p>
      </div>

      <div className="grid gap-4 sm:grid-cols-3">
        <StatCard
          title="Active Gate Sessions"
          value={sessions.filter((s) => s.status === "ACTIVE").length}
          icon={<ShieldCheck className="h-5 w-5" />}
          accent="emerald"
        />
        <StatCard
          title="Completed Today"
          value={sessions.filter((s) => s.status === "COMPLETED").length}
          icon={<CheckCircle2 className="h-5 w-5" />}
          accent="cyan"
        />
        <StatCard
          title="Flagged Alerts"
          value={sessions.filter((s) => s.status === "FLAGGED").length}
          icon={<AlertTriangle className="h-5 w-5" />}
          accent="rose"
        />
      </div>

      <form
        onSubmit={handleVerifyAndCheckIn}
        className="rounded-xl border border-slate-800 bg-slate-900/80 p-5"
      >
        <h2 className="mb-3 flex items-center gap-2 text-sm font-semibold text-white">
          <QrCode className="h-4 w-4 text-emerald-400" /> QR Gate Scanner
        </h2>
        <div className="grid gap-3 sm:grid-cols-3">
          <input
            value={qrInput}
            onChange={(e) => setQrInput(e.target.value)}
            placeholder="Paste or scan QR token..."
            required
            className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100"
          />
          <input
            value={plateInput}
            onChange={(e) => setPlateInput(e.target.value)}
            placeholder="Observed license plate (e.g. KA01AB1234)"
            className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100"
          />
          <button
            type="submit"
            className="rounded-lg bg-emerald-600 px-4 py-2 text-sm font-semibold text-white hover:bg-emerald-500"
          >
            Verify &amp; Check In
          </button>
        </div>
        {verifyMsg && <p className="mt-3 text-xs text-emerald-300">{verifyMsg}</p>}
      </form>

      <DataTable
        data={sessions}
        columns={cols}
        searchPlaceholder="Search plate or booking..."
        searchFilter={(s, q) =>
          s.booking_reference.toLowerCase().includes(q) ||
          s.vehicle_plate_observed.toLowerCase().includes(q)
        }
      />
    </div>
  );
};
