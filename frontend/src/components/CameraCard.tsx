import { Camera as CameraType } from "../types";
import { Camera } from "lucide-react";

interface CameraCardProps {
  camera: CameraType;
}

export default function CameraCard({ camera }: CameraCardProps) {
  const getBorderColor = () => {
    if (camera.detectionStatus === "weapon") return "border-red-500";
    if (camera.detectionStatus === "shoplifting") return "border-orange-500";
    return "border-gray-700";
  };

  const getDetectionText = () => {
    if (camera.detectionStatus === "weapon") return "Weapon detected";
    if (camera.detectionStatus === "shoplifting") return "Shoplifting detected";
    return "No threat detected";
  };

  const getDetectionColor = () => {
    if (camera.detectionStatus === "weapon") return "text-red-500";
    if (camera.detectionStatus === "shoplifting") return "text-orange-500";
    return "text-green-500";
  };

  return (
    <div
      className={`bg-gray-800 rounded-lg border-2 ${getBorderColor()} overflow-hidden`}
    >
      <div className="p-4 bg-gray-900 border-b border-gray-700">
        <h3 className="text-white font-semibold">{camera.name}</h3>
        <p className="text-gray-400 text-sm">{camera.id}</p>
      </div>

      <div className="aspect-video bg-gray-950 flex items-center justify-center">
        <Camera size={64} className="text-gray-700" />
      </div>

      <div className="p-4">
        <p className={`font-medium ${getDetectionColor()}`}>
          {getDetectionText()}
        </p>
      </div>
    </div>
  );
}
