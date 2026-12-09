import React, { useEffect, useState } from "react";
import { Activity, CheckCircle2, Clock, Wrench } from "lucide-react";
import { StatCard } from "../components/ui/StatCard";
import { DataTable, type Column } from "../components/ui/DataTable";
import { StatusBadge } from "../components/ui/StatusBadge";
import { parkingApi, sessionApi } from "../services/endpoints";
import type { ParkingSession, ParkingSlot } from "../types";

export const OperatorDashboard: React.FC = () => {
  const [slots, setSlots] = useState<ParkingSlot[]>([]);
  const [sessions, setSessions] = useState<ParkingSession[]>([]);

  const loadData = async () => {
    const [slotRes, sessRes] = await Promise.all([
      parkingApi.listSlots(),
      sessionApi.list(),
    ]);
    setSlots(slotRes.data.results);
    setSessions(sessRes.data.results);
  };

  useEffect(() => {
    void loadData();
  }, []);

  const handleToggleMaintenance = async (slot: ParkingSlot) => {
    const nextStatus = slot.status === "MAINTENANCE" ? "AVAILABLE" : "MAINTENANCE";
    await parkingApi.updateSlotStatus(slot.id, nextStatus);
    await loadData();
  };

  const slotCols: Column<ParkingSlot>[] = [
    { key: "code", header: "Slot", render: (s) => <span className="font-mono font-semibold">{s.slot_code}</span> },
    { key: "zone", header: "Zone", render: (s) => s.zone_name },
    { key: "type", header: "Type", render: (s) => s.slot_type },
    { key: "status", header: "Status", render: (s) => <StatusBadge status={s.status} /> },
    {
      key: "action",
      header: "Action",
      render: (s) => (
        <button
          type="button"
          onClick={() => void handleToggleMaintenance(s)}
          className="rounded border border-slate-700 px-2.5 py-1 text-xs text-slate-200 hover:bg-slate-800"
        >
          {s.status === "MAINTENANCE" ? "Mark Available" : "Set Maintenance"}
        </button>
      ),
    },
  ];

  const activeSessions = sessions.filter((s) => s.status === "ACTIVE").length;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Operator &amp; Attendant Console</h1>
        <p className="text-sm text-slate-400">Monitor slot occupancy, active sessions, and slot condition</p>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard title="Total Slots" value={slots.length} icon={<Activity className="h-5 w-5" />} accent="cyan" />
        <StatCard
          title="Available"
          value={slots.filter((s) => s.status === "AVAILABLE").length}
          icon={<CheckCircle2 className="h-5 w-5" />}
          accent="emerald"
        />
        <StatCard title="Active Sessions" value={activeSessions} icon={<Clock className="h-5 w-5" />} accent="amber" />
        <StatCard
          title="Maintenance"
          value={slots.filter((s) => s.status === "MAINTENANCE").length}
          icon={<Wrench className="h-5 w-5" />}
          accent="rose"
        />
      </div>

      <DataTable
        data={slots}
        columns={slotCols}
        searchPlaceholder="Search slot code..."
        searchFilter={(s, q) => s.slot_code.toLowerCase().includes(q)}
      />
    </div>
  );
};
