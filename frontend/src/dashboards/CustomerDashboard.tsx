import React, { useEffect, useState } from "react";
import { Car, CreditCard, MapPin, QrCode, Ticket } from "lucide-react";
import { StatCard } from "../components/ui/StatCard";
import { DataTable, type Column } from "../components/ui/DataTable";
import { StatusBadge } from "../components/ui/StatusBadge";
import { facilityApi, paymentApi, reservationApi, vehicleApi } from "../services/endpoints";
import type { ParkingFacility, Reservation, Vehicle } from "../types";

export const CustomerDashboard: React.FC = () => {
  const [facilities, setFacilities] = useState<ParkingFacility[]>([]);
  const [reservations, setReservations] = useState<Reservation[]>([]);
  const [vehicles, setVehicles] = useState<Vehicle[]>([]);
  const [qrPreview, setQrPreview] = useState<{ ref: string; img: string } | null>(null);
  const [message, setMessage] = useState("");

  const loadData = async () => {
    const [facRes, resRes, vehRes] = await Promise.all([
      facilityApi.list(),
      reservationApi.list(),
      vehicleApi.list(),
    ]);
    setFacilities(facRes.data.results);
    setReservations(resRes.data.results);
    setVehicles(vehRes.data.results);
  };

  useEffect(() => {
    void loadData();
  }, []);

  const handlePay = async (reservationId: string) => {
    await paymentApi.pay({ reservation: reservationId, payment_method: "SANDBOX_CARD", card_last4: "4242" });
    setMessage("Payment succeeded and reservation confirmed!");
    await loadData();
  };

  const handleViewQr = async (reservationId: string) => {
    const res = await reservationApi.getQrCode(reservationId);
    setQrPreview({ ref: res.data.booking_reference, img: res.data.qr_image_base64 });
  };

  const handleCancel = async (reservationId: string) => {
    await reservationApi.cancel(reservationId, "Cancelled from Driver Portal");
    setMessage("Reservation cancelled.");
    await loadData();
  };

  const cols: Column<Reservation>[] = [
    { key: "ref", header: "Reference", render: (r) => <span className="font-mono text-xs">{r.booking_reference}</span> },
    { key: "fac", header: "Facility", render: (r) => r.facility_name },
    { key: "slot", header: "Slot", render: (r) => r.slot_code },
    { key: "amount", header: "Amount", render: (r) => `$${r.total_amount}` },
    { key: "status", header: "Status", render: (r) => <StatusBadge status={r.status} /> },
    {
      key: "actions",
      header: "Actions",
      render: (r) => (
        <div className="flex flex-wrap gap-1.5">
          {r.status === "PENDING_PAYMENT" && (
            <button
              type="button"
              onClick={() => void handlePay(r.id)}
              className="rounded bg-emerald-600 px-2 py-1 text-xs font-medium text-white hover:bg-emerald-500"
            >
              Pay Now
            </button>
          )}
          {(r.status === "CONFIRMED" || r.status === "ACTIVE") && (
            <button
              type="button"
              onClick={() => void handleViewQr(r.id)}
              className="inline-flex items-center gap-1 rounded border border-slate-700 px-2 py-1 text-xs text-slate-200 hover:bg-slate-800"
            >
              <QrCode className="h-3 w-3" /> QR
            </button>
          )}
          {(r.status === "PENDING_PAYMENT" || r.status === "CONFIRMED") && (
            <button
              type="button"
              onClick={() => void handleCancel(r.id)}
              className="rounded border border-rose-500/40 px-2 py-1 text-xs text-rose-300 hover:bg-rose-500/10"
            >
              Cancel
            </button>
          )}
        </div>
      ),
    },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Driver Portal</h1>
        <p className="text-sm text-slate-400">Find nearby parking, manage bookings, payments, and gate QR passes</p>
      </div>

      {message && (
        <div className="rounded-lg border border-emerald-500/30 bg-emerald-500/10 p-3 text-sm text-emerald-300">
          {message}
        </div>
      )}

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard title="Nearby Hubs" value={facilities.length} icon={<MapPin className="h-5 w-5" />} accent="emerald" />
        <StatCard title="My Bookings" value={reservations.length} icon={<Ticket className="h-5 w-5" />} accent="cyan" />
        <StatCard title="Registered Vehicles" value={vehicles.length} icon={<Car className="h-5 w-5" />} accent="amber" />
        <StatCard
          title="Active Passes"
          value={reservations.filter((r) => r.status === "CONFIRMED" || r.status === "ACTIVE").length}
          icon={<CreditCard className="h-5 w-5" />}
          accent="emerald"
        />
      </div>

      {qrPreview && (
        <div className="flex items-center justify-between rounded-xl border border-emerald-500/30 bg-slate-900 p-4">
          <div className="flex items-center gap-4">
            <img src={qrPreview.img} alt="Booking QR" className="h-24 w-24 rounded-lg bg-white p-1" />
            <div>
              <p className="text-sm font-semibold text-white">Gate QR Pass: {qrPreview.ref}</p>
              <p className="text-xs text-slate-400">Present this QR code at the facility entry/exit gate.</p>
            </div>
          </div>
          <button
            type="button"
            onClick={() => setQrPreview(null)}
            className="rounded border border-slate-700 px-3 py-1 text-xs text-slate-300"
          >
            Close
          </button>
        </div>
      )}

      <DataTable
        data={reservations}
        columns={cols}
        searchPlaceholder="Search booking reference..."
        searchFilter={(r, q) =>
          r.booking_reference.toLowerCase().includes(q) || r.facility_name.toLowerCase().includes(q)
        }
      />
    </div>
  );
};
