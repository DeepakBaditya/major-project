import { Camera, Alert } from "../types";

export const mockCameras: Camera[] = [
  {
    id: "cam-001",
    name: "Main Entrance",
    status: "online",
    detectionStatus: "no-threat",
  },
  {
    id: "cam-002",
    name: "Checkout Area",
    status: "online",
    detectionStatus: "shoplifting",
  },
  {
    id: "cam-003",
    name: "Electronics Section",
    status: "online",
    detectionStatus: "weapon",
  },
  {
    id: "cam-004",
    name: "Back Storage",
    status: "online",
    detectionStatus: "no-threat",
  },
];

export const mockAlerts: Alert[] = [];
