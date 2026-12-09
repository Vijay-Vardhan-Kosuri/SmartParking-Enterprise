import React, { useEffect, useState } from "react";
import { facilityApi, reservationApi, vehicleApi } from "../services/endpoints";
import type { ParkingFacility, ParkingSlot, Reservation, Vehicle } from "../types";
import { DataTable, type Column } from "../components/ui/DataTable";
import { StatusBadge } from "../components/ui/StatusBadge";

export const ReservationsPage: React.FC = () => {
  const [reservations, setReservations] = useState<Reservation[]>([]);
  const [facilities, setFacilities] = useState<ParkingFacility[]>([]);
  const [slots, setSlots] = useState<ParkingSlot[]>([]);
  const [vehicles, setVehicles] = useState<Vehicle[]>([]);
  const [selectedFacility, setSelectedFacility] = useState("");
  const [selectedSlot, setSelectedSlot] = useState("");
  const [selectedVehicle, setSelectedVehicle] = useState("");
  const [hours, setHours] = useState(2);
  const [statusMsg, setStatusMsg] = useState("");

  const loadAll = async () => {
    const [resRes, facRes, vehRes] = await Promise.all([
      reservationApi.list(),
      facilityApi.list(),
      vehicleApi.list(),
    ]);
    setReservations(resRes.data.results);
    setFacilities(facRes.data.results);
    setVehicles(vehRes.data.results);
  };

  useEffect(() => {
    void loadAll();
  }, []);

  useEffect(() => {
    if (!selectedFacility) return;
    const now = new Date();
    const end = new Date(now.getTime() + hours * 3600 * 1000);
    void reservationApi
      .availableSlots({
        facility: selectedFacility,
        start_time: now.toISOString(),
        end_time: end.toISOString(),
      })
      .then((res) => setSlots(res.data));
  }, [selectedFacility, hours]);

  const handleBook = async (e: React.FormEvent) => {
    e.preventDefault();
    setStatusMsg("");
    const start = new Date();
    const end = new Date(start.getTime() + hours * 3600 * 1000);
    try {
      await reservationApi.create({
        slot: selectedSlot,
        vehicle: selectedVehicle || null,
        start_time: start.toISOString(),
        end_time: end.toISOString(),
      });
      setStatusMsg("Reservation created! Complete payment on the Driver Portal.");
      await loadAll();
    } catch (err: any) {
      setStatusMsg(err?.response?.data?.detail || "Could not create reservation.");
    }
  };

  const cols: Column<Reservation>[] = [
    { key: "ref", header: "Booking Ref", render: (r) => <span className="font-mono text-xs">{r.booking_reference}</span> },
    { key: "fac", header: "Facility", render: (r) => r.facility_name },
    { key: "slot", header: "Slot", render: (r) => r.slot_code },
    { key: "amount", header: "Total", render: (r) => `$${r.total_amount}` },
    { key: "status", header: "Status", render: (r) => <StatusBadge status={r.status} /> },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Reservations &amp; Slot Booking</h1>
        <p className="text-sm text-slate-400">Concurrency-safe slot reservation with instant QR pass</p>
      </div>

      <form onSubmit={handleBook} className="grid gap-3 rounded-xl border border-slate-800 bg-slate-900/70 p-4 sm:grid-cols-5">
        <select
          value={selectedFacility}
          onChange={(e) => setSelectedFacility(e.target.value)}
          required
          className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100"
        >
          <option value="">Select Facility</option>
          {facilities.map((f) => (
            <option key={f.id} value={f.id}>
              {f.name}
            </option>
          ))}
        </select>

        <select
          value={selectedSlot}
          onChange={(e) => setSelectedSlot(e.target.value)}
          required
          className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100"
        >
          <option value="">Select Available Slot</option>
          {slots.map((s) => (
            <option key={s.id} value={s.id}>
              {s.slot_code} ({s.slot_type})
            </option>
          ))}
        </select>

        <select
          value={selectedVehicle}
          onChange={(e) => setSelectedVehicle(e.target.value)}
          className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100"
        >
          <option value="">Optional Vehicle</option>
          {vehicles.map((v) => (
            <option key={v.id} value={v.id}>
              {v.license_plate} ({v.make})
            </option>
          ))}
        </select>

        <input
          type="number"
          min={1}
          max={24}
          value={hours}
          onChange={(e) => setHours(Number(e.target.value))}
          className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100"
        />

        <button
          type="submit"
          className="rounded-lg bg-emerald-600 px-4 py-2 text-sm font-semibold text-white hover:bg-emerald-500"
        >
          Reserve Slot
        </button>
      </form>

      {statusMsg && (
        <div className="rounded-lg border border-emerald-500/30 bg-emerald-500/10 p-3 text-sm text-emerald-300">
          {statusMsg}
        </div>
      )}

      <DataTable
        data={reservations}
        columns={cols}
        searchPlaceholder="Search booking reference..."
        searchFilter={(r, q) => r.booking_reference.toLowerCase().includes(q)}
      />
    </div>
  );
};
