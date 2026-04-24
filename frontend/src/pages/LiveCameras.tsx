import { useState, type Dispatch, type SetStateAction } from "react";
import CameraCard from "../components/CameraCard";
import CameraFeedCard from "../components/CameraFeedCard";
import { mockCameras } from "../data/mockData";
import { Alert, Camera } from "../types";

interface LiveCamerasProps {
  alerts: Alert[];
  setAlerts: Dispatch<SetStateAction<Alert[]>>;
}

export default function LiveCameras({ setAlerts }: LiveCamerasProps) {
  const [cameraStatus, setCameraStatus] = useState<
    Record<string, Camera["detectionStatus"]>
  >({});
  const backendUrl =
    import.meta.env.VITE_BACKEND_URL ?? "http://localhost:5000";

  const currentCameras = mockCameras.map((camera) => ({
    ...camera,
    detectionStatus: cameraStatus[camera.id] ?? camera.detectionStatus,
  }));

  const handleAlert = (alert: Alert) => {
    setAlerts((prev) => [alert, ...prev]);
    setCameraStatus((prev) => ({
      ...prev,
      [alert.cameraId]: alert.type === "weapon" ? "weapon" : "shoplifting",
    }));
  };

  const handleStatusChange = (
    cameraId: string,
    status: Camera["detectionStatus"],
  ) => {
    setCameraStatus((prev) => ({
      ...prev,
      [cameraId]: status,
    }));
  };

  return (
    <div>
      <h1 className="text-3xl font-bold text-white mb-8">Live Cameras</h1>

      <div className="grid gap-6 mb-8">
        <CameraFeedCard
          camera={currentCameras[0]}
          socketUrl={backendUrl}
          onAlert={handleAlert}
          onStatusChange={handleStatusChange}
        />
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {currentCameras.slice(1).map((camera) => (
          <CameraCard key={camera.id} camera={camera} />
        ))}
      </div>
    </div>
  );
}
