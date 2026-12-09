import React, { useEffect, useState } from "react";
import { Bell, CheckCheck } from "lucide-react";
import { notificationApi } from "../services/endpoints";
import type { NotificationItem } from "../types";

export const NotificationsPage: React.FC = () => {
  const [items, setItems] = useState<NotificationItem[]>([]);

  const load = async () => {
    const res = await notificationApi.list();
    setItems(res.data.results);
  };

  useEffect(() => {
    void load();
  }, []);

  const markAll = async () => {
    await notificationApi.markAllRead();
    await load();
  };

  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Notifications</h1>
          <p className="text-sm text-slate-400">Booking, payment, gate entry/exit, and system alerts</p>
        </div>
        <button
          type="button"
          onClick={() => void markAll()}
          className="inline-flex items-center gap-1.5 rounded-lg border border-slate-700 px-3 py-2 text-xs font-medium text-slate-200 hover:bg-slate-800"
        >
          <CheckCheck className="h-4 w-4 text-emerald-400" /> Mark All Read
        </button>
      </div>

      <div className="space-y-3">
        {items.length === 0 ? (
          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-8 text-center text-sm text-slate-400">
            No notifications yet.
          </div>
        ) : (
          items.map((n) => (
            <div
              key={n.id}
              className={`flex items-start gap-3 rounded-xl border p-4 ${
                n.is_read ? "border-slate-800 bg-slate-900/50" : "border-emerald-500/30 bg-slate-900"
              }`}
            >
              <Bell className="mt-0.5 h-4 w-4 text-emerald-400" />
              <div className="flex-1">
                <p className="text-sm font-semibold text-white">{n.title}</p>
                <p className="mt-0.5 text-xs text-slate-300">{n.message}</p>
              </div>
              <span className="text-[10px] uppercase text-slate-500">{n.category}</span>
            </div>
          ))
        )}
      </div>
    </div>
  );
};
