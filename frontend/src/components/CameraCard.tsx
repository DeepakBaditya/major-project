import { Camera as CameraType } from "../types";
import { AlertCircle, Signal } from "lucide-react";

interface CameraCardProps {
  camera: CameraType;
}

export default function CameraCard({ camera }: CameraCardProps) {
  const getBorderColor = () => {
    if (camera.detectionStatus === "weapon") return "border-red-500";
    if (camera.detectionStatus === "shoplifting") return "border-orange-500";
    return "border-gray-600";
  };

  const getDetectionBgColor = () => {
    if (camera.detectionStatus === "weapon") return "bg-red-500/10";
    if (camera.detectionStatus === "shoplifting") return "bg-orange-500/10";
    return "bg-green-500/10";
  };

  const getDetectionText = () => {
    if (camera.detectionStatus === "weapon") return "⚠ Weapon Detected";
    if (camera.detectionStatus === "shoplifting")
      return "⚠ Shoplifting Detected";
    return "✓ All Clear";
  };

  const getDetectionColor = () => {
    if (camera.detectionStatus === "weapon") return "text-red-400";
    if (camera.detectionStatus === "shoplifting") return "text-orange-400";
    return "text-green-400";
  };

  const getStatusDotColor = () => {
    return camera.status === "online" ? "bg-green-500" : "bg-red-500";
  };

  return (
    <div
      className={`relative bg-gray-900 border-2 ${getBorderColor()} overflow-hidden rounded aspect-video flex flex-col`}
    >
      {/* Header */}
      <div className="absolute top-0 left-0 right-0 p-2 bg-black/60 flex items-center justify-between z-10">
        <div className="flex items-center gap-2">
          <div className={`w-2 h-2 rounded-full ${getStatusDotColor()}`} />
          <h3 className="text-white font-bold text-sm">{camera.name}</h3>
        </div>
        <p className="text-gray-300 text-xs">{camera.id}</p>
      </div>

      {/* Main video area */}
      <div className="flex-1 bg-gray-950 flex items-center justify-center">
        <Signal size={48} className="text-gray-700" />
      </div>

      {/* Status footer */}
      <div
        className={`absolute bottom-0 left-0 right-0 p-2 ${getDetectionBgColor()} border-t border-gray-600 flex items-center gap-2`}
      >
        {camera.detectionStatus !== "no-threat" && (
          <AlertCircle size={16} className={getDetectionColor()} />
        )}
        <p className={`font-semibold text-xs ${getDetectionColor()}`}>
          {getDetectionText()}
        </p>
      </div>
    </div>
  );
}
