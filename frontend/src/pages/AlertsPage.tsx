import { useEffect, useMemo, useState } from "react";
import { useDetection } from "../contexts/DetectionContext";
import { useAuth } from "../contexts/AuthContext";
import { Alert } from "../types";

const API_BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

interface AlertHistoryItem {
  id: string;
  camera_id: string;
  camera_name: string;
  alert_type: "weapon" | "shoplifting";
  timestamp: string;
  alert_message?: string;
  has_image?: boolean;
  image_url?: string;
  video_path?: string;
  video_url?: string;
  video_extension?: string;
  email_sent?: boolean;
}

export default function AlertsPage() {
  const { alerts, setAlerts } = useDetection();
  const { isAuthenticated } = useAuth();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function loadHistory() {
      const token = localStorage.getItem("access_token");
      if (!isAuthenticated || !token) {
        return;
      }

      setLoading(true);
      setError(null);

      try {
        const response = await fetch(`${API_BASE_URL}/api/alerts/history?limit=50`, {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        });

        const data = await response.json();
        if (!response.ok) {
          throw new Error(data.error || "Failed to load alerts history");
        }

        const mapped: Alert[] = (data.alerts || []).map((item: AlertHistoryItem) => ({
          id: item.id,
          cameraId: item.camera_id,
          cameraName: item.camera_name,
          type: item.alert_type,
          timestamp: item.timestamp,
          message: item.alert_message || `${item.alert_type} detected`,
          imageUrl: item.image_url || undefined,
          videoPath: item.video_url || item.video_path,
          emailSent: item.email_sent,
        }));

        setAlerts(mapped);
      } catch (err) {
        const message = err instanceof Error ? err.message : "Failed to load alerts";
        setError(message);
      } finally {
        setLoading(false);
      }
    }

    loadHistory();
  }, [isAuthenticated, setAlerts]);

  const sortedAlerts = useMemo(
    () => [...alerts].sort((a, b) => new Date(b.timestamp).getTime() - new Date(a.timestamp).getTime()),
    [alerts],
  );

  const formatTime = (timestamp: string) => new Date(timestamp).toLocaleString();

  const getAlertBadge = (type: "weapon" | "shoplifting") => {
    if (type === "weapon") {
      return (
        <span className="px-3 py-1 bg-red-600/20 text-red-500 rounded-full text-sm font-medium">
          Weapon
        </span>
      );
    }
    return (
      <span className="px-3 py-1 bg-orange-600/20 text-orange-500 rounded-full text-sm font-medium">
        Shoplifting
      </span>
    );
  };

  return (
    <div>
      <h1 className="text-3xl font-bold text-white mb-8">Alerts</h1>

      {error && <div className="mb-4 text-red-400">{error}</div>}
      {loading && <div className="mb-4 text-gray-300">Loading alerts...</div>}

      <div className="bg-gray-800 rounded-lg border border-gray-700 overflow-hidden">
        <table className="w-full">
          <thead className="bg-gray-900">
            <tr>
              <th className="px-6 py-4 text-left text-gray-400 font-medium">Camera</th>
              <th className="px-6 py-4 text-left text-gray-400 font-medium">Alert</th>
              <th className="px-6 py-4 text-left text-gray-400 font-medium">Message</th>
              <th className="px-6 py-4 text-left text-gray-400 font-medium">Image</th>
              <th className="px-6 py-4 text-left text-gray-400 font-medium">Time</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-700">
            {sortedAlerts.map((alert) => (
              <tr key={alert.id} className="hover:bg-gray-750">
                <td className="px-6 py-4 text-white">
                  <div className="font-semibold">{alert.cameraName}</div>
                  <div className="text-gray-400 text-sm">{alert.cameraId}</div>
                </td>
                <td className="px-6 py-4">{getAlertBadge(alert.type)}</td>
                <td className="px-6 py-4 text-gray-300">{alert.message || "-"}</td>
                <td className="px-6 py-4 text-gray-300">
                  {alert.imageUrl ? (
                    <img
                      src={alert.imageUrl}
                      alt="alert"
                      className="w-24 h-16 object-cover rounded border border-gray-600"
                    />
                  ) : (
                    "No image"
                  )}
                </td>
                <td className="px-6 py-4 text-gray-300">{formatTime(alert.timestamp)}</td>
              </tr>
            ))}
            {sortedAlerts.length === 0 && !loading && (
              <tr>
                <td colSpan={5} className="px-6 py-6 text-center text-gray-400">
                  No alerts yet.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
