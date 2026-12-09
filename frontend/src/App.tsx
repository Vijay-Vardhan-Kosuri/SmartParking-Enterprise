import React from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { AuthProvider, useAuth } from "./contexts/AuthContext";
import { ProtectedRoute } from "./components/ProtectedRoute";
import { DashboardLayout } from "./layouts/DashboardLayout";
import { LoginPage, ROLE_HOME_ROUTE } from "./pages/LoginPage";
import { RegisterPage } from "./pages/RegisterPage";
import { UnauthorizedPage } from "./pages/UnauthorizedPage";
import { SuperAdminDashboard } from "./dashboards/SuperAdminDashboard";
import { ParkingAdminDashboard } from "./dashboards/ParkingAdminDashboard";
import { OperatorDashboard } from "./dashboards/OperatorDashboard";
import { CustomerDashboard } from "./dashboards/CustomerDashboard";
import { SecurityDashboard } from "./dashboards/SecurityDashboard";
import { FinanceDashboard } from "./dashboards/FinanceDashboard";
import { FacilitiesPage } from "./pages/FacilitiesPage";
import { ReservationsPage } from "./pages/ReservationsPage";
import { VehiclesPage } from "./pages/VehiclesPage";
import { UsersRbacPage } from "./pages/UsersRbacPage";
import { NotificationsPage } from "./pages/NotificationsPage";

const RootRedirect: React.FC = () => {
  const { user, loading } = useAuth();
  if (loading) return null;
  if (!user) return <Navigate to="/login" replace />;
  return <Navigate to={ROLE_HOME_ROUTE[user.primary_role] || "/dashboard/customer"} replace />;
};

export const App: React.FC = () => {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<RootRedirect />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
          <Route path="/unauthorized" element={<UnauthorizedPage />} />

          <Route
            path="/dashboard/super-admin"
            element={
              <ProtectedRoute allowedRoles={["SUPER_ADMIN"]}>
                <DashboardLayout>
                  <SuperAdminDashboard />
                </DashboardLayout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/dashboard/parking-admin"
            element={
              <ProtectedRoute allowedRoles={["SUPER_ADMIN", "PARKING_ADMIN"]}>
                <DashboardLayout>
                  <ParkingAdminDashboard />
                </DashboardLayout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/dashboard/operator"
            element={
              <ProtectedRoute allowedRoles={["SUPER_ADMIN", "PARKING_OPERATOR"]}>
                <DashboardLayout>
                  <OperatorDashboard />
                </DashboardLayout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/dashboard/customer"
            element={
              <ProtectedRoute allowedRoles={["SUPER_ADMIN", "CUSTOMER"]}>
                <DashboardLayout>
                  <CustomerDashboard />
                </DashboardLayout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/dashboard/security"
            element={
              <ProtectedRoute allowedRoles={["SUPER_ADMIN", "SECURITY_OFFICER"]}>
                <DashboardLayout>
                  <SecurityDashboard />
                </DashboardLayout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/dashboard/finance"
            element={
              <ProtectedRoute allowedRoles={["SUPER_ADMIN", "FINANCE_MANAGER"]}>
                <DashboardLayout>
                  <FinanceDashboard />
                </DashboardLayout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/facilities"
            element={
              <ProtectedRoute>
                <DashboardLayout>
                  <FacilitiesPage />
                </DashboardLayout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/reservations"
            element={
              <ProtectedRoute>
                <DashboardLayout>
                  <ReservationsPage />
                </DashboardLayout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/vehicles"
            element={
              <ProtectedRoute allowedRoles={["SUPER_ADMIN", "CUSTOMER"]}>
                <DashboardLayout>
                  <VehiclesPage />
                </DashboardLayout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/users"
            element={
              <ProtectedRoute allowedRoles={["SUPER_ADMIN"]}>
                <DashboardLayout>
                  <UsersRbacPage />
                </DashboardLayout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/notifications"
            element={
              <ProtectedRoute>
                <DashboardLayout>
                  <NotificationsPage />
                </DashboardLayout>
              </ProtectedRoute>
            }
          />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
};

export default App;
