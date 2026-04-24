import { Alert } from "../types";

interface AlertsPageProps {
  alerts: Alert[];
}

export default function AlertsPage({ alerts }: AlertsPageProps) {
  const formatTime = (timestamp: string) => {
    return new Date(timestamp).toLocaleString();
  };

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

      <div className="bg-gray-800 rounded-lg border border-gray-700 overflow-hidden">
        <table className="w-full">
          <thead className="bg-gray-900">
            <tr>
              <th className="px-6 py-4 text-left text-gray-400 font-medium">
                Camera ID
              </th>
              <th className="px-6 py-4 text-left text-gray-400 font-medium">
                Camera Name
              </th>
              <th className="px-6 py-4 text-left text-gray-400 font-medium">
                Alert Type
              </th>
              <th className="px-6 py-4 text-left text-gray-400 font-medium">
                Time
              </th>
              <th className="px-6 py-4 text-left text-gray-400 font-medium">
                Image
              </th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-700">
            {alerts.map((alert) => (
              <tr key={alert.id} className="hover:bg-gray-750">
                <td className="px-6 py-4 text-gray-300">{alert.cameraId}</td>
                <td className="px-6 py-4 text-white">{alert.cameraName}</td>
                <td className="px-6 py-4">{getAlertBadge(alert.type)}</td>
                <td className="px-6 py-4 text-gray-300">
                  {formatTime(alert.timestamp)}
                </td>
                <td className="px-6 py-4">
                  {alert.image ? (
                    <img
                      src={alert.image}
                      alt="Alert snapshot"
                      className="w-16 h-16 object-cover rounded"
                    />
                  ) : (
                    <span className="text-gray-500">No image</span>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
