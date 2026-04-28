import { Camera, AlertTriangle, ShoppingBag } from 'lucide-react';
import { mockCameras, mockAlerts } from '../data/mockData';

export default function Dashboard() {
  const totalCameras = mockCameras.length;
  const weaponAlerts = mockAlerts.filter(a => a.type === 'weapon').length;
  const shopliftingAlerts = mockAlerts.filter(a => a.type === 'shoplifting').length;

  return (
    <div>
      <h1 className="text-3xl font-bold text-white mb-8">Dashboard</h1>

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
