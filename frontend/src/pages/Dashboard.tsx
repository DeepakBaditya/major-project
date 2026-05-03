import {
  Camera,
  AlertTriangle,
  ShoppingBag,
  Shield,
  Activity,
} from "lucide-react";
import { mockCameras, mockAlerts } from "../data/mockData";

export default function Dashboard() {
  const totalCameras = mockCameras.length;
  const weaponAlerts = mockAlerts.filter((a) => a.type === "weapon").length;
  const shopliftingAlerts = mockAlerts.filter(
    (a) => a.type === "shoplifting",
  ).length;
  const systemStatus = "Active";

  return (
    <div>
      {/* Project Header */}
      <div className="mb-8">
        <div className="flex items-start justify-between">
          <div>
            <h1 className="text-4xl font-bold text-white mb-2">
              Security Monitoring System
            </h1>
            <p className="text-gray-400 text-lg mb-4">
              AI-Powered Detection Dashboard
            </p>
            <div className="flex items-center gap-6">
              <div className="flex items-center gap-2">
                <Shield className="text-green-500" size={20} />
                <span className="text-gray-300">
                  <span className="font-semibold text-green-500">Active</span> •
                  Weapon & Shoplifting Detection
                </span>
              </div>
              <div className="flex items-center gap-2">
                <Activity className="text-blue-500" size={20} />
                <span className="text-gray-300">
                  Real-time Monitoring Enabled
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Project Description Card */}
      <div className="bg-gradient-to-r from-blue-900/30 to-purple-900/30 rounded-lg p-6 border border-blue-700/50 mb-8">
        <h2 className="text-xl font-semibold text-white mb-2">
          System Overview
        </h2>
        <p className="text-gray-300 text-sm leading-relaxed">
          This YOLOv8-powered detection system continuously monitors camera
          feeds for weapons and shoplifting activities. The system uses advanced
          computer vision to identify and alert on suspicious activities in
          real-time, helping maintain security across monitored locations.
        </p>
        <div className="mt-4 grid grid-cols-3 gap-4 text-sm">
          <div className="flex flex-col">
            <span className="text-gray-400">Detection Model</span>
            <span className="text-white font-semibold">YOLOv8</span>
          </div>
          <div className="flex flex-col">
            <span className="text-gray-400">Detection Types</span>
            <span className="text-white font-semibold">2 Categories</span>
          </div>
          <div className="flex flex-col">
            <span className="text-gray-400">Processing</span>
            <span className="text-white font-semibold">Real-time</span>
          </div>
        </div>
      </div>

      <h2 className="text-2xl font-bold text-white mb-6">Live Statistics</h2>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-gray-400 font-medium">Total Cameras</h3>
            <div className="w-12 h-12 bg-blue-600/20 rounded-lg flex items-center justify-center">
              <Camera className="text-blue-500" size={24} />
            </div>
          </div>
          <p className="text-4xl font-bold text-white">{totalCameras}</p>
        </div>

        <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-gray-400 font-medium">Weapon Alerts</h3>
            <div className="w-12 h-12 bg-red-600/20 rounded-lg flex items-center justify-center">
              <AlertTriangle className="text-red-500" size={24} />
            </div>
          </div>
          <p className="text-4xl font-bold text-white">{weaponAlerts}</p>
        </div>

        <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-gray-400 font-medium">Shoplifting Alerts</h3>
            <div className="w-12 h-12 bg-orange-600/20 rounded-lg flex items-center justify-center">
              <ShoppingBag className="text-orange-500" size={24} />
            </div>
          </div>
          <p className="text-4xl font-bold text-white">{shopliftingAlerts}</p>
        </div>
      </div>
    </div>
  );
}
