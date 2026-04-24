import { Camera, Alert } from '../types';

export const mockCameras: Camera[] = [
  {
    id: 'cam-001',
    name: 'Main Entrance',
    status: 'online',
    detectionStatus: 'no-threat',
  },
  {
    id: 'cam-002',
    name: 'Checkout Area',
    status: 'online',
    detectionStatus: 'shoplifting',
  },
  {
    id: 'cam-003',
    name: 'Electronics Section',
    status: 'online',
    detectionStatus: 'weapon',
  },
  {
    id: 'cam-004',
    name: 'Back Storage',
    status: 'online',
    detectionStatus: 'no-threat',
  },
];

export const mockAlerts: Alert[] = [
  {
    id: 'alert-001',
    cameraId: 'cam-003',
    cameraName: 'Electronics Section',
    type: 'weapon',
    timestamp: '2026-03-12T14:32:00',
  },
  {
    id: 'alert-002',
    cameraId: 'cam-002',
    cameraName: 'Checkout Area',
    type: 'shoplifting',
    timestamp: '2026-03-12T14:28:00',
  },
  {
    id: 'alert-003',
    cameraId: 'cam-003',
    cameraName: 'Electronics Section',
    type: 'weapon',
    timestamp: '2026-03-12T13:15:00',
  },
  {
    id: 'alert-004',
    cameraId: 'cam-002',
    cameraName: 'Checkout Area',
    type: 'shoplifting',
    timestamp: '2026-03-12T12:45:00',
  },
  {
    id: 'alert-005',
    cameraId: 'cam-001',
    cameraName: 'Main Entrance',
    type: 'weapon',
    timestamp: '2026-03-12T11:20:00',
  },
];
