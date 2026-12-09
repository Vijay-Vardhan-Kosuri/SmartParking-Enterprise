import React from "react";
import { Link } from "react-router-dom";
import { ShieldOff } from "lucide-react";

export const UnauthorizedPage: React.FC = () => {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-slate-950 px-4 text-center">
      <ShieldOff className="h-12 w-12 text-rose-400" />
      <h1 className="mt-4 text-2xl font-bold text-white">Access Denied</h1>
      <p className="mt-2 max-w-md text-sm text-slate-400">
        Your current role does not have permission to access this workspace.
      </p>
      <Link
        to="/login"
        className="mt-6 rounded-lg bg-emerald-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-emerald-500"
      >
        Return to Sign In
      </Link>
    </div>
  );
};
