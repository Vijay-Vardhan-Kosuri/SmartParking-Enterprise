import React, { useState } from "react";
import { NavLink, useNavigate } from "react-router-dom";
import {
  Activity,
  Bell,
  Building2,
  Car,
  CreditCard,
  LayoutDashboard,
  LogOut,
  Menu,
  QrCode,
  ShieldCheck,
  Ticket,
  Users,
  X,
} from "lucide-react";
import { useAuth } from "../contexts/AuthContext";
import type { RoleCode } from "../types";

interface NavItem {
  label: string;
  to: string;
  icon: React.ReactNode;
  roles: RoleCode[];
}

const NAV_ITEMS: NavItem[] = [
  {
    label: "Super Admin",
    to: "/dashboard/super-admin",
    icon: <ShieldCheck className="h-4 w-4" />,
    roles: ["SUPER_ADMIN"],
  },
  {
    label: "Facility Admin",
    to: "/dashboard/parking-admin",
    icon: <Building2 className="h-4 w-4" />,
    roles: ["SUPER_ADMIN", "PARKING_ADMIN"],
  },
  {
    label: "Operator Console",
    to: "/dashboard/operator",
    icon: <Activity className="h-4 w-4" />,
    roles: ["SUPER_ADMIN", "PARKING_OPERATOR"],
  },
  {
    label: "Driver Portal",
    to: "/dashboard/customer",
    icon: <LayoutDashboard className="h-4 w-4" />,
    roles: ["SUPER_ADMIN", "CUSTOMER"],
  },
  {
    label: "Security Gate",
    to: "/dashboard/security",
    icon: <QrCode className="h-4 w-4" />,
    roles: ["SUPER_ADMIN", "SECURITY_OFFICER"],
  },
  {
    label: "Finance & Revenue",
    to: "/dashboard/finance",
    icon: <CreditCard className="h-4 w-4" />,
    roles: ["SUPER_ADMIN", "FINANCE_MANAGER"],
  },
  {
    label: "Facilities & Slots",
    to: "/facilities",
    icon: <Building2 className="h-4 w-4" />,
    roles: ["SUPER_ADMIN", "PARKING_ADMIN", "PARKING_OPERATOR", "CUSTOMER"],
  },
  {
    label: "Reservations",
    to: "/reservations",
    icon: <Ticket className="h-4 w-4" />,
    roles: ["SUPER_ADMIN", "PARKING_ADMIN", "PARKING_OPERATOR", "CUSTOMER", "SECURITY_OFFICER"],
  },
  {
    label: "My Vehicles",
    to: "/vehicles",
    icon: <Car className="h-4 w-4" />,
    roles: ["SUPER_ADMIN", "CUSTOMER"],
  },
  {
    label: "User & RBAC",
    to: "/users",
    icon: <Users className="h-4 w-4" />,
    roles: ["SUPER_ADMIN"],
  },
];

export const DashboardLayout: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [mobileOpen, setMobileOpen] = useState(false);

  const visibleNav = NAV_ITEMS.filter(
    (item) => user && item.roles.includes(user.primary_role)
  );

  const handleLogout = async () => {
    await logout();
    navigate("/login");
  };

  return (
    <div className="flex h-screen overflow-hidden bg-slate-950 text-slate-100">
      {/* Fixed Sidebar */}
      <aside
        className={`fixed inset-y-0 left-0 z-40 flex w-64 flex-col border-r border-slate-800 bg-slate-900 transition-transform lg:static lg:translate-x-0 ${
          mobileOpen ? "translate-x-0" : "-translate-x-full"
        }`}
      >
        <div className="flex h-16 items-center justify-between border-b border-slate-800 px-5">
          <div className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-emerald-500/15 text-emerald-400">
              <Car className="h-5 w-5" />
            </div>
            <div>
              <span className="text-base font-bold tracking-tight text-white">SmartParking</span>
              <p className="text-[10px] uppercase tracking-widest text-emerald-400">Urban Mobility</p>
            </div>
          </div>
          <button
            type="button"
            onClick={() => setMobileOpen(false)}
            className="text-slate-400 lg:hidden"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        <nav className="flex-1 space-y-1 overflow-y-auto px-3 py-4">
          {visibleNav.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              onClick={() => setMobileOpen(false)}
              className={({ isActive }) =>
                `flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition ${
                  isActive
                    ? "bg-emerald-500/15 text-emerald-300 border border-emerald-500/30"
                    : "text-slate-400 hover:bg-slate-800/70 hover:text-slate-100"
                }`
              }
            >
              {item.icon}
              <span>{item.label}</span>
            </NavLink>
          ))}
        </nav>

        <div className="border-t border-slate-800 p-4">
          <div className="mb-3 rounded-lg bg-slate-950/70 p-3">
            <p className="truncate text-sm font-medium text-slate-200">{user?.full_name}</p>
            <p className="truncate text-xs text-slate-400">{user?.email}</p>
            <span className="mt-1.5 inline-block rounded bg-amber-500/15 px-2 py-0.5 text-[10px] font-semibold text-amber-300">
              {user?.primary_role.replace(/_/g, " ")}
            </span>
          </div>
          <button
            type="button"
            onClick={handleLogout}
            className="flex w-full items-center justify-center gap-2 rounded-lg border border-slate-700 py-2 text-xs font-medium text-slate-300 transition hover:bg-slate-800"
          >
            <LogOut className="h-4 w-4" />
            Sign Out
          </button>
        </div>
      </aside>

      {/* Independently Scrollable Content Area */}
      <div className="flex flex-1 flex-col overflow-hidden">
        <header className="flex h-16 items-center justify-between border-b border-slate-800 bg-slate-900/60 px-6">
          <button
            type="button"
            onClick={() => setMobileOpen(true)}
            className="rounded-lg border border-slate-700 p-2 text-slate-300 lg:hidden"
          >
            <Menu className="h-5 w-5" />
          </button>
          <div className="hidden text-sm text-slate-400 lg:block">
            Enterprise Parking Slot Reservation &amp; Gate Control
          </div>
          <div className="flex items-center gap-3">
            <NavLink
              to="/notifications"
              className="rounded-lg border border-slate-800 bg-slate-900 p-2 text-slate-300 hover:border-slate-700"
              title="Notifications"
            >
              <Bell className="h-4 w-4" />
            </NavLink>
          </div>
        </header>

        <main className="flex-1 overflow-y-auto p-6">{children}</main>
      </div>
    </div>
  );
};
