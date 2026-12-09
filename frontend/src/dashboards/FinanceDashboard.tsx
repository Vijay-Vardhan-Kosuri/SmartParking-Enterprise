import React, { useEffect, useState } from "react";
import { CheckCheck, CreditCard, DollarSign, RotateCcw } from "lucide-react";
import { StatCard } from "../components/ui/StatCard";
import { DataTable, type Column } from "../components/ui/DataTable";
import { StatusBadge } from "../components/ui/StatusBadge";
import { analyticsApi, paymentApi } from "../services/endpoints";
import type { AnalyticsOverview, Payment } from "../types";

export const FinanceDashboard: React.FC = () => {
  const [payments, setPayments] = useState<Payment[]>([]);
  const [overview, setOverview] = useState<AnalyticsOverview | null>(null);

  const loadData = async () => {
    const [payRes, ovRes] = await Promise.all([paymentApi.list(), analyticsApi.overview()]);
    setPayments(payRes.data.results);
    setOverview(ovRes.data);
  };

  useEffect(() => {
    void loadData();
  }, []);

  const handleReconcile = async (id: string) => {
    await paymentApi.reconcile(id);
    await loadData();
  };

  const handleRefund = async (p: Payment) => {
    await paymentApi.refund(p.id, p.amount, "Authorized by Finance Manager");
    await loadData();
  };

  const cols: Column<Payment>[] = [
    { key: "txn", header: "Transaction", render: (p) => <span className="font-mono text-xs">{p.transaction_reference}</span> },
    { key: "booking", header: "Booking", render: (p) => p.booking_reference },
    { key: "amount", header: "Amount", render: (p) => `$${p.amount}` },
    { key: "status", header: "Status", render: (p) => <StatusBadge status={p.status} /> },
    {
      key: "reconciled",
      header: "Reconciled",
      render: (p) => (p.is_reconciled ? "Yes" : "Pending"),
    },
    {
      key: "actions",
      header: "Actions",
      render: (p) => (
        <div className="flex gap-2">
          {!p.is_reconciled && p.status === "SUCCEEDED" && (
            <button
              type="button"
              onClick={() => void handleReconcile(p.id)}
              className="rounded bg-emerald-600 px-2.5 py-1 text-xs text-white hover:bg-emerald-500"
            >
              Reconcile
            </button>
          )}
          {p.status === "SUCCEEDED" && (
            <button
              type="button"
              onClick={() => void handleRefund(p)}
              className="rounded border border-amber-500/40 px-2.5 py-1 text-xs text-amber-300"
            >
              Refund
            </button>
          )}
        </div>
      ),
    },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Finance &amp; Revenue Operations</h1>
        <p className="text-sm text-slate-400">Reconcile transactions, process refunds, and monitor revenue</p>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard
          title="Daily Revenue"
          value={`$${(overview?.daily_revenue ?? 0).toFixed(2)}`}
          icon={<DollarSign className="h-5 w-5" />}
          accent="emerald"
        />
        <StatCard
          title="Monthly Revenue"
          value={`$${(overview?.monthly_revenue ?? 0).toFixed(2)}`}
          icon={<CreditCard className="h-5 w-5" />}
          accent="amber"
        />
        <StatCard
          title="Reconciled Txns"
          value={payments.filter((p) => p.is_reconciled).length}
          icon={<CheckCheck className="h-5 w-5" />}
          accent="cyan"
        />
        <StatCard
          title="Refunded Txns"
          value={payments.filter((p) => p.status === "REFUNDED").length}
          icon={<RotateCcw className="h-5 w-5" />}
          accent="rose"
        />
      </div>

      <DataTable
        data={payments}
        columns={cols}
        searchPlaceholder="Search transaction or booking..."
        searchFilter={(p, q) =>
          p.transaction_reference.toLowerCase().includes(q) ||
          p.booking_reference.toLowerCase().includes(q)
        }
      />
    </div>
  );
};
