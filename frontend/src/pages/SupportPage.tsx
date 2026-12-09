import React, { useEffect, useState } from "react";
import { supportApi } from "../services/endpoints";
import type { SupportTicket } from "../types";
import { DataTable, type Column } from "../components/ui/DataTable";
import { StatusBadge } from "../components/ui/StatusBadge";

export const SupportPage: React.FC = () => {
  const [tickets, setTickets] = useState<SupportTicket[]>([]);
  const [category, setCategory] = useState("BOOKING");
  const [priority, setPriority] = useState("MEDIUM");
  const [subject, setSubject] = useState("");
  const [description, setDescription] = useState("");

  const load = async () => {
    const res = await supportApi.list();
    setTickets(res.data.results);
  };

  useEffect(() => {
    void load();
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    await supportApi.create({ category, priority, subject, description });
    setSubject("");
    setDescription("");
    await load();
  };

  const cols: Column<SupportTicket>[] = [
    { key: "num", header: "Ticket #", render: (t) => <span className="font-mono text-xs">{t.ticket_number}</span> },
    { key: "sub", header: "Subject", render: (t) => t.subject },
    { key: "cat", header: "Category", render: (t) => t.category },
    { key: "prio", header: "Priority", render: (t) => <StatusBadge status={t.priority} /> },
    { key: "stat", header: "Status", render: (t) => <StatusBadge status={t.status} /> },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Support &amp; Complaints</h1>
        <p className="text-sm text-slate-400">Submit issues and track administrator responses</p>
      </div>

      <form onSubmit={handleSubmit} className="grid gap-3 rounded-xl border border-slate-800 bg-slate-900/70 p-4 sm:grid-cols-4">
        <select
          value={category}
          onChange={(e) => setCategory(e.target.value)}
          className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100"
        >
          <option value="BOOKING">Booking Issue</option>
          <option value="PAYMENT">Payment / Refund</option>
          <option value="FACILITY">Facility / Slot</option>
          <option value="SECURITY">Security</option>
        </select>
        <select
          value={priority}
          onChange={(e) => setPriority(e.target.value)}
          className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100"
        >
          <option value="LOW">Low</option>
          <option value="MEDIUM">Medium</option>
          <option value="HIGH">High</option>
          <option value="URGENT">Urgent</option>
        </select>
        <input
          value={subject}
          onChange={(e) => setSubject(e.target.value)}
          placeholder="Subject"
          required
          className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100 sm:col-span-2"
        />
        <textarea
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          placeholder="Describe your issue..."
          required
          rows={2}
          className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100 sm:col-span-3"
        />
        <button type="submit" className="rounded-lg bg-emerald-600 px-4 py-2 text-sm font-semibold text-white">
          Submit Ticket
        </button>
      </form>

      <DataTable
        data={tickets}
        columns={cols}
        searchPlaceholder="Search tickets..."
        searchFilter={(t, q) =>
          t.subject.toLowerCase().includes(q) || t.ticket_number.toLowerCase().includes(q)
        }
      />
    </div>
  );
};
