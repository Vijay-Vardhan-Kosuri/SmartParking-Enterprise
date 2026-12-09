import React, { useEffect, useState } from "react";
import { Building2, Layers, ParkingSquare, Wrench } from "lucide-react";
import { StatCard } from "../components/ui/StatCard";
import { DataTable, type Column } from "../components/ui/DataTable";
import { StatusBadge } from "../components/ui/StatusBadge";
import { facilityApi, parkingApi } from "../services/endpoints";
import type { ParkingFacility, ParkingSlot } from "../types";

export const ParkingAdminDashboard: React.FC = () => {
  const [facilities, setFacilities] = useState<ParkingFacility[]>([]);
  const [slots, setSlots] = useState<ParkingSlot[]>([]);

  useEffect(() => {
    const load = async () => {
      const [facRes, slotRes] = await Promise.all([
        facilityApi.list(),
        parkingApi.listSlots(),
      ]);
      setFacilities(facRes.data.results);
      setSlots(slotRes.data.results);
    };
    void load();
  }, []);

  const availableCount = slots.filter((s) => s.status === "AVAILABLE").length;
  const maintenanceCount = slots.filter((s) => s.status === "MAINTENANCE" || s.status === "DAMAGED").length;

  const facilityCols: Column<ParkingFacility>[] = [
    { key: "name", header: "Facility", render: (f) => <span className="font-medium">{f.name}</span> },
    { key: "code", header: "Code", render: (f) => <span className="font-mono text-xs">{f.code}</span> },
    { key: "city", header: "City", render: (f) => f.city },
    {
      key: "slots",
      header: "Available / Total",
      render: (f) => `${f.available_slots_count} / ${f.total_slots_count}`,
    },
    {
      key: "status",
      header: "Status",
      render: (f) => <StatusBadge status={f.is_active ? "ACTIVE" : "CANCELLED"} />,
    },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Parking Administrator Workspace</h1>
        <p className="text-sm text-slate-400">Manage facilities, zones, capacity, pricing, and staff</p>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard
          title="Managed Facilities"
          value={facilities.length}
          icon={<Building2 className="h-5 w-5" />}
          accent="emerald"
        />
        <StatCard
          title="Configured Slots"
          value={slots.length}
          icon={<ParkingSquare className="h-5 w-5" />}
          accent="cyan"
        />
        <StatCard
          title="Available Now"
          value={availableCount}
          icon={<Layers className="h-5 w-5" />}
          accent="amber"
        />
        <StatCard
          title="Maintenance / Damaged"
          value={maintenanceCount}
          icon={<Wrench className="h-5 w-5" />}
          accent="rose"
        />
      </div>

      <DataTable
        data={facilities}
        columns={facilityCols}
        searchPlaceholder="Search facilities..."
        searchFilter={(f, q) => f.name.toLowerCase().includes(q) || f.city.toLowerCase().includes(q)}
      />
    </div>
  );
};
