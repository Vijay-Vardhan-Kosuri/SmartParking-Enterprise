import React, { useState } from "react";
import { useAuth } from "../contexts/AuthContext";
import { apiClient } from "../services/api";
import { formatRoleLabel } from "../utils/formatters";

export const ProfilePage: React.FC = () => {
  const { user } = useAuth();
  const [fullName, setFullName] = useState(user?.full_name || "");
  const [phone, setPhone] = useState(user?.phone_number || "");
  const [savedMsg, setSavedMsg] = useState("");

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiClient.patch("/auth/profile/", { full_name: fullName, phone_number: phone });
    setSavedMsg("Profile updated successfully.");
  };

  return (
    <div className="max-w-xl space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">My Profile</h1>
        <p className="text-sm text-slate-400">Manage your personal details and account role</p>
      </div>

      {savedMsg && (
        <div className="rounded-lg border border-emerald-500/30 bg-emerald-500/10 p-3 text-sm text-emerald-300">
          {savedMsg}
        </div>
      )}

      <form onSubmit={handleSave} className="space-y-4 rounded-xl border border-slate-800 bg-slate-900/70 p-6">
        <div>
          <label className="mb-1 block text-xs text-slate-400">Email</label>
          <input
            value={user?.email || ""}
            disabled
            className="w-full rounded-lg border border-slate-800 bg-slate-950 px-3 py-2 text-sm text-slate-400"
          />
        </div>
        <div>
          <label className="mb-1 block text-xs text-slate-400">Role</label>
          <input
            value={formatRoleLabel(user?.primary_role || "")}
            disabled
            className="w-full rounded-lg border border-slate-800 bg-slate-950 px-3 py-2 text-sm text-emerald-400"
          />
        </div>
        <div>
          <label className="mb-1 block text-xs text-slate-300">Full Name</label>
          <input
            value={fullName}
            onChange={(e) => setFullName(e.target.value)}
            className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100"
          />
        </div>
        <div>
          <label className="mb-1 block text-xs text-slate-300">Phone Number</label>
          <input
            value={phone}
            onChange={(e) => setPhone(e.target.value)}
            className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100"
          />
        </div>
        <button type="submit" className="rounded-lg bg-emerald-600 px-5 py-2 text-sm font-semibold text-white">
          Save Changes
        </button>
      </form>
    </div>
  );
};
