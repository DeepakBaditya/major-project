import { useState } from "react";
import { AuthProvider, useAuth } from "./contexts/AuthContext";
import { DetectionProvider } from "./contexts/DetectionContext";
import LoginPage from "./pages/LoginPage";
import SignupPage from "./pages/SignupPage";
import Dashboard from "./pages/Dashboard";
import LiveCameras from "./pages/LiveCameras";
import AlertsPage from "./pages/AlertsPage";
import Sidebar from "./components/Sidebar";

function AppContent() {
  const { isAuthenticated } = useAuth();
  const [currentPage, setCurrentPage] = useState("dashboard");
  const [authPage, setAuthPage] = useState<"login" | "signup">("login");

  if (!isAuthenticated) {
    if (authPage === "signup") {
      return <SignupPage onSwitchToLogin={() => setAuthPage("login")} />;
    }
    return <LoginPage onSwitchToSignup={() => setAuthPage("signup")} />;
  }

  const renderPage = () => {
    switch (currentPage) {
      case "dashboard":
        return <Dashboard />;
      case "cameras":
        return <LiveCameras />;
      case "alerts":
        return <AlertsPage />;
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
      <DetectionProvider>
        <AppContent />
      </DetectionProvider>
    </AuthProvider>
  );
}

export default App;
