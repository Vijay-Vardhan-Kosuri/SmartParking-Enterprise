import React, { useEffect, useState } from "react";
import { Car, Trash2 } from "lucide-react";
import { vehicleApi } from "../services/endpoints";
import type { Vehicle } from "../types";

export const VehiclesPage: React.FC = () => {
  const [vehicles, setVehicles] = useState<Vehicle[]>([]);
  const [plate, setPlate] = useState("");
  const [make, setMake] = useState("");
  const [modelName, setModelName] = useState("");
  const [vehicleType, setVehicleType] = useState("SEDAN");

  const load = async () => {
    const res = await vehicleApi.list();
    setVehicles(res.data.results);
  };

  useEffect(() => {
    void load();
  }, []);

  const handleAdd = async (e: React.FormEvent) => {
    e.preventDefault();
    await vehicleApi.create({
      license_plate: plate,
      make,
      model_name: modelName,
      vehicle_type: vehicleType,
      is_ev: vehicleType === "EV",
    });
    setPlate("");
    setMake("");
    setModelName("");
    await load();
  };

  const handleDelete = async (id: string) => {
    await vehicleApi.remove(id);
    await load();
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">My Vehicles</h1>
        <p className="text-sm text-slate-400">Register vehicles for faster reservation checkout and gate recognition</p>
      </div>

      <form onSubmit={handleAdd} className="grid gap-3 rounded-xl border border-slate-800 bg-slate-900/70 p-4 sm:grid-cols-5">
        <input
          value={plate}
          onChange={(e) => setPlate(e.target.value)}
          placeholder="License Plate (e.g. KA01MJ2026)"
          required
          className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100"
        />
        <input
          value={make}
          onChange={(e) => setMake(e.target.value)}
          placeholder="Make (e.g. Tesla)"
          required
          className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100"
        />
        <input
          value={modelName}
          onChange={(e) => setModelName(e.target.value)}
          placeholder="Model (e.g. Model 3)"
          required
          className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100"
        />
        <select
          value={vehicleType}
          onChange={(e) => setVehicleType(e.target.value)}
          className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100"
        >
          <option value="SEDAN">Sedan</option>
          <option value="SUV">SUV</option>
          <option value="EV">Electric Vehicle</option>
          <option value="MOTORCYCLE">Motorcycle</option>
        </select>
        <button type="submit" className="rounded-lg bg-emerald-600 px-4 py-2 text-sm font-semibold text-white">
          Register Vehicle
        </button>
      </form>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {vehicles.map((v) => (
          <div key={v.id} className="flex items-center justify-between rounded-xl border border-slate-800 bg-slate-900/80 p-4">
            <div className="flex items-center gap-3">
              <div className="rounded-lg bg-emerald-500/10 p-2.5 text-emerald-400">
                <Car className="h-5 w-5" />
              </div>
              <div>
                <p className="font-mono text-sm font-bold text-white">{v.license_plate}</p>
                <p className="text-xs text-slate-400">
                  {v.make} {v.model_name} • {v.vehicle_type}
                </p>
              </div>
            </div>
            <button
              type="button"
              onClick={() => void handleDelete(v.id)}
              className="rounded p-1.5 text-slate-400 hover:bg-slate-800 hover:text-rose-400"
              title="Remove vehicle"
            >
              <Trash2 className="h-4 w-4" />
            </button>
          </div>
        ))}
      </div>
    </div>
  );
};
