import React, { useEffect, useState } from "react";
import { adminApi } from "../services/endpoints";
import type { User } from "../types";
import { DataTable, type Column } from "../components/ui/DataTable";
import { StatusBadge } from "../components/ui/StatusBadge";

export const UsersRbacPage: React.FC = () => {
  const [users, setUsers] = useState<User[]>([]);

  const load = async () => {
    const res = await adminApi.listUsers();
    setUsers(res.data.results);
  };

  useEffect(() => {
    void load();
  }, []);

  const toggleActive = async (u: User) => {
    if (u.is_active) {
      await adminApi.deactivateUser(u.id);
    } else {
      await adminApi.activateUser(u.id);
    }
    await load();
  };

  const cols: Column<User>[] = [
    { key: "name", header: "Full Name", render: (u) => u.full_name },
    { key: "email", header: "Email", render: (u) => u.email },
    { key: "role", header: "Role", render: (u) => <StatusBadge status={u.primary_role} /> },
    { key: "status", header: "Status", render: (u) => <StatusBadge status={u.is_active ? "ACTIVE" : "CANCELLED"} /> },
    {
      key: "action",
      header: "Action",
      render: (u) => (
        <button
          type="button"
          onClick={() => void toggleActive(u)}
          className="rounded border border-slate-700 px-2.5 py-1 text-xs text-slate-200 hover:bg-slate-800"
        >
          {u.is_active ? "Deactivate" : "Activate"}
        </button>
      ),
    },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Users &amp; RBAC Governance</h1>
        <p className="text-sm text-slate-400">Manage administrative, operator, security, finance, and driver accounts</p>
      </div>
      <DataTable
        data={users}
        columns={cols}
        searchPlaceholder="Search by name or email..."
        searchFilter={(u, q) => u.email.toLowerCase().includes(q) || u.full_name.toLowerCase().includes(q)}
      />
    </div>
  );
};
