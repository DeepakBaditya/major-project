import { createContext, ReactNode, useContext, useState } from "react";
import { Alert, Camera } from "../types";
import { mockAlerts, mockCameras } from "../data/mockData";

interface DetectionContextValue {
  cameras: Camera[];
  alerts: Alert[];
  setAlerts: (alerts: Alert[]) => void;
  updateCameraStatus: (
    cameraId: string,
    detectionStatus: Camera["detectionStatus"],
  ) => void;
  addAlert: (alert: Alert) => void;
}

const DetectionContext = createContext<DetectionContextValue | undefined>(
  undefined,
);

export function DetectionProvider({ children }: { children: ReactNode }) {
  const [cameras, setCameras] = useState<Camera[]>(mockCameras);
  const [alerts, setAlerts] = useState<Alert[]>(mockAlerts);

  const updateCameraStatus = (
    cameraId: string,
    detectionStatus: Camera["detectionStatus"],
  ) => {
    setCameras((prev) =>
      prev.map((camera) =>
        camera.id === cameraId ? { ...camera, detectionStatus } : camera,
      ),
    );
  };

  const addAlert = (alert: Alert) => {
    setAlerts((prev) => [alert, ...prev].slice(0, 30));
  };

  return (
    <DetectionContext.Provider
      value={{ cameras, alerts, setAlerts, updateCameraStatus, addAlert }}
    >
      {children}
    </DetectionContext.Provider>
  );
}

export function useDetection() {
  const context = useContext(DetectionContext);
  if (!context) {
    throw new Error("useDetection must be used within DetectionProvider");
  }
  return context;
}
