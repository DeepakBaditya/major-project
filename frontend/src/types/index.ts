export interface Camera {
  id: string;
  name: string;
  status: "online" | "offline";
  detectionStatus: "no-threat" | "weapon" | "shoplifting";
  videoUrl?: string;
}

export interface Alert {
  id: string;
  cameraId: string;
  cameraName: string;
  type: "weapon" | "shoplifting";
  timestamp: string;
  image?: string;
}

export interface DashboardStats {
  totalCameras: number;
  weaponAlerts: number;
  shopliftingAlerts: number;
}
