import { useState } from "react";
import { AuthProvider, useAuth } from "./contexts/AuthContext";
import LoginPage from "./pages/LoginPage";
import Dashboard from "./pages/Dashboard";
import LiveCameras from "./pages/LiveCameras";
import AlertsPage from "./pages/AlertsPage";
import Sidebar from "./components/Sidebar";
import { mockAlerts } from "./data/mockData";
import { Alert } from "./types";

function AppContent() {
  const { isAuthenticated } = useAuth();
  const [currentPage, setCurrentPage] = useState("dashboard");
  const [alerts, setAlerts] = useState<Alert[]>(mockAlerts);

  if (!isAuthenticated) {
    return <LoginPage />;
  }

  const renderPage = () => {
    switch (currentPage) {
      case "dashboard":
        return <Dashboard />;
      case "cameras":
        return <LiveCameras alerts={alerts} setAlerts={setAlerts} />;
      case "alerts":
        return <AlertsPage alerts={alerts} />;
      default:
        return <Dashboard />;
    }
  };

  return (
    <div className="flex min-h-screen bg-gray-950">
      <Sidebar currentPage={currentPage} onNavigate={setCurrentPage} />
      <main className="flex-1 p-8">{renderPage()}</main>
    </div>
  );
}

function App() {
  return (
    <AuthProvider>
      <AppContent />
    </AuthProvider>
  );
}

export default App;
