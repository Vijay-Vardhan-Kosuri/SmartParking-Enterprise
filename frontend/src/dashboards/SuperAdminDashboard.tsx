import React, { useEffect, useState } from "react";
import { Building2, DollarSign, ShieldAlert, Users } from "lucide-react";
import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { StatCard } from "../components/ui/StatCard";
import { DataTable, type Column } from "../components/ui/DataTable";
import { StatusBadge } from "../components/ui/StatusBadge";
import { adminApi, analyticsApi } from "../services/endpoints";
import type { AnalyticsOverview, AuditLogItem, User } from "../types";

export const SuperAdminDashboard: React.FC = () => {
  const [overview, setOverview] = useState<AnalyticsOverview | null>(null);
  const [users, setUsers] = useState<User[]>([]);
  const [logs, setLogs] = useState<AuditLogItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const load = async () => {
      try {
        const [ovRes, usersRes, logsRes] = await Promise.all([
          analyticsApi.overview(),
          adminApi.listUsers(),
          adminApi.listAuditLogs(),
        ]);
        setOverview(ovRes.data);
        setUsers(usersRes.data.results);
        setLogs(logsRes.data.results);
      } finally {
        setLoading(false);
      }
    };
    void load();
  }, []);

  const userColumns: Column<User>[] = [
    { key: "name", header: "Name", render: (u) => <span className="font-medium">{u.full_name}</span> },
    { key: "email", header: "Email", render: (u) => u.email },
    { key: "role", header: "Role", render: (u) => <StatusBadge status={u.primary_role} /> },
    {
      key: "active",
      header: "Status",
      render: (u) => <StatusBadge status={u.is_active ? "ACTIVE" : "CANCELLED"} />,
    },
  ];

  const logColumns: Column<AuditLogItem>[] = [
    { key: "action", header: "Action", render: (l) => <span className="font-mono text-xs">{l.action}</span> },
    { key: "actor", header: "Actor", render: (l) => l.actor_email || "System" },
    { key: "resource", header: "Resource", render: (l) => l.resource_type },
    { key: "severity", header: "Severity", render: (l) => <StatusBadge status={l.severity} /> },
  ];

  if (loading) {
    return <div className="text-sm text-slate-400">Loading Super Admin telemetry...</div>;
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Platform Command Center</h1>
        <p className="text-sm text-slate-400">System-wide governance, revenue, RBAC, and audit telemetry</p>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard
          title="Active Facilities"
          value={overview?.total_facilities ?? 0}
          subtitle={`${overview?.total_slots ?? 0} total slots`}
          icon={<Building2 className="h-5 w-5" />}
          accent="emerald"
        />
        <StatCard
          title="Monthly Revenue"
          value={`$${(overview?.monthly_revenue ?? 0).toFixed(2)}`}
          subtitle={`Daily: $${(overview?.daily_revenue ?? 0).toFixed(2)}`}
          icon={<DollarSign className="h-5 w-5" />}
          accent="amber"
        />
        <StatCard
          title="Platform Users"
          value={users.length}
          subtitle="Across 6 RBAC roles"
          icon={<Users className="h-5 w-5" />}
          accent="cyan"
        />
        <StatCard
          title="Audit Events"
          value={logs.length}
          subtitle={`${overview?.utilization_percent ?? 0}% utilization`}
          icon={<ShieldAlert className="h-5 w-5" />}
          accent="rose"
        />
      </div>

      <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-5">
        <h2 className="mb-4 text-base font-semibold text-white">14-Day Revenue Trend</h2>
        <div className="h-64 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={overview?.daily_trend ?? []}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
              <XAxis dataKey="date" stroke="#94a3b8" fontSize={12} />
              <YAxis stroke="#94a3b8" fontSize={12} />
              <Tooltip
                contentStyle={{ backgroundColor: "#0f172a", borderColor: "#334155", color: "#f8fafc" }}
              />
              <Area type="monotone" dataKey="revenue" stroke="#10b981" fill="#10b981" fillOpacity={0.2} />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <div>
          <h2 className="mb-3 text-base font-semibold text-white">User Accounts</h2>
          <DataTable
            data={users}
            columns={userColumns}
            searchPlaceholder="Filter users..."
            searchFilter={(u, q) =>
              u.email.toLowerCase().includes(q) || u.full_name.toLowerCase().includes(q)
            }
          />
        </div>
        <div>
          <h2 className="mb-3 text-base font-semibold text-white">Recent Audit Logs</h2>
          <DataTable
            data={logs}
            columns={logColumns}
            searchPlaceholder="Filter audit actions..."
            searchFilter={(l, q) =>
              l.action.toLowerCase().includes(q) || l.actor_email.toLowerCase().includes(q)
            }
          />
        </div>
      </div>
    </div>
  );
};
