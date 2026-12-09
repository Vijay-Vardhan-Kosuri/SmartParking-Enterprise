import React, { useEffect, useState } from "react";
import { MapPin, Plus } from "lucide-react";
import { facilityApi } from "../services/endpoints";
import { useAuth } from "../contexts/AuthContext";
import type { ParkingFacility } from "../types";
import { StatusBadge } from "../components/ui/StatusBadge";

export const FacilitiesPage: React.FC = () => {
  const { hasPermission } = useAuth();
  const [facilities, setFacilities] = useState<ParkingFacility[]>([]);
  const [search, setSearch] = useState("");
  const [name, setName] = useState("");
  const [code, setCode] = useState("");
  const [city, setCity] = useState("");
  const [address, setAddress] = useState("");
  const [capacity, setCapacity] = useState(50);

  const load = async () => {
    const res = await facilityApi.list(search ? { search } : undefined);
    setFacilities(res.data.results);
  };

  useEffect(() => {
    void load();
  }, []);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    await facilityApi.create({ name, code, city, address, total_capacity: capacity });
    setName("");
    setCode("");
    setCity("");
    setAddress("");
    await load();
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white">Parking Facilities</h1>
          <p className="text-sm text-slate-400">Discover smart parking hubs and live slot capacity</p>
        </div>
        <div className="flex gap-2">
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search by city or name..."
            className="rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 text-sm text-slate-100"
          />
          <button
            type="button"
            onClick={() => void load()}
            className="rounded-lg bg-emerald-600 px-4 py-2 text-sm font-medium text-white"
          >
            Search
          </button>
        </div>
      </div>

      {hasPermission("facilities.manage") && (
        <form
          onSubmit={handleCreate}
          className="grid gap-3 rounded-xl border border-slate-800 bg-slate-900/70 p-4 sm:grid-cols-6"
        >
          <input
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="Facility Name"
            required
            className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100"
          />
          <input
            value={code}
            onChange={(e) => setCode(e.target.value)}
            placeholder="Code (e.g. HUB-01)"
            required
            className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100"
          />
          <input
            value={city}
            onChange={(e) => setCity(e.target.value)}
            placeholder="City"
            required
            className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100"
          />
          <input
            value={address}
            onChange={(e) => setAddress(e.target.value)}
            placeholder="Street Address"
            required
            className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100"
          />
          <input
            type="number"
            value={capacity}
            onChange={(e) => setCapacity(Number(e.target.value))}
            min={1}
            className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100"
          />
          <button
            type="submit"
            className="inline-flex items-center justify-center gap-1 rounded-lg bg-emerald-600 px-3 py-2 text-sm font-semibold text-white hover:bg-emerald-500"
          >
            <Plus className="h-4 w-4" /> Add Hub
          </button>
        </form>
      )}

      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
        {facilities.map((fac) => (
          <div key={fac.id} className="rounded-xl border border-slate-800 bg-slate-900/80 p-5">
            <div className="flex items-start justify-between">
              <div>
                <h3 className="text-base font-semibold text-white">{fac.name}</h3>
                <p className="mt-1 flex items-center gap-1 text-xs text-slate-400">
                  <MapPin className="h-3.5 w-3.5 text-emerald-400" /> {fac.address}, {fac.city}
                </p>
              </div>
              <StatusBadge status={fac.is_active ? "ACTIVE" : "CANCELLED"} />
            </div>
            <div className="mt-4 flex items-center justify-between border-t border-slate-800 pt-3 text-xs text-slate-300">
              <span>Code: {fac.code}</span>
              <span className="font-semibold text-emerald-400">
                {fac.available_slots_count} / {fac.total_slots_count} available
              </span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
