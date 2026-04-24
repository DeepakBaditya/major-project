import { useEffect, useRef, useState } from "react";
import { io, Socket } from "socket.io-client";
import { Camera, Alert } from "../types";

interface CameraFeedCardProps {
  camera: Camera;
  socketUrl: string;
  onAlert: (alert: Alert) => void;
  onStatusChange: (cameraId: string, status: Camera["detectionStatus"]) => void;
}

export default function CameraFeedCard({
  camera,
  socketUrl,
  onAlert,
  onStatusChange,
}: CameraFeedCardProps) {
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const socketRef = useRef<Socket | null>(null);
  const [status, setStatus] = useState<Camera["detectionStatus"]>(
    camera.detectionStatus,
  );
  const [processedImage, setProcessedImage] = useState<string>("");
  const [labelText, setLabelText] = useState<string>(
    "Waiting for detection...",
  );
  const [streamError, setStreamError] = useState<string>("");
  const alertSentRef = useRef(false);

  useEffect(() => {
    const startVideo = async () => {
      try {
        const stream = await navigator.mediaDevices.getUserMedia({
          video: true,
          audio: false,
        });
        if (videoRef.current) {
          videoRef.current.srcObject = stream;
          await videoRef.current.play();
        }
      } catch (error) {
        setStreamError(
          "Unable to access camera. Please allow camera access and refresh the page.",
        );
      }
    };

    startVideo();

    return () => {
      if (videoRef.current?.srcObject instanceof MediaStream) {
        videoRef.current.srcObject.getTracks().forEach((track) => track.stop());
      }
    };
  }, []);

  useEffect(() => {
    socketRef.current = io(socketUrl, {
      transports: ["websocket"],
    });

    socketRef.current.on("processed_frame", (payload) => {
      if (!payload || payload.cameraId !== camera.id) {
        return;
      }

      if (payload.image) {
        setProcessedImage(payload.image);
      }

      const labels: string[] = payload.detectedLabels || [];
      const hasWeapon = payload.alert === true;
      const nextStatus: Camera["detectionStatus"] = hasWeapon
        ? "weapon"
        : labels.length > 0
          ? "shoplifting"
          : "no-threat";

      setStatus(nextStatus);
      onStatusChange(camera.id, nextStatus);

      if (hasWeapon) {
        setLabelText(`Weapon detected: ${labels.join(", ")}`);
        if (!alertSentRef.current) {
          onAlert({
            id: `alert-${camera.id}-${Date.now()}`,
            cameraId: camera.id,
            cameraName: camera.name,
            type: "weapon",
            timestamp: new Date().toISOString(),
            image: processedImage,
          });
          alertSentRef.current = true;
        }
      } else if (labels.length > 0) {
        setLabelText(`Detected: ${labels.join(", ")}`);
        alertSentRef.current = false;
      } else {
        setLabelText("No threat detected");
        alertSentRef.current = false;
      }
    });

    return () => {
      socketRef.current?.disconnect();
    };
  }, [camera.id, camera.name, onAlert, onStatusChange, socketUrl]);

  useEffect(() => {
    const interval = window.setInterval(() => {
      if (!videoRef.current || !canvasRef.current || !socketRef.current) {
        return;
      }

      const video = videoRef.current;
      const canvas = canvasRef.current;
      canvas.width = video.videoWidth || 640;
      canvas.height = video.videoHeight || 480;
      const ctx = canvas.getContext("2d");
      if (!ctx) return;

      ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
      const frameData = canvas.toDataURL("image/jpeg", 0.7);
      socketRef.current.emit("video_frame", {
        image: frameData,
        cameraId: camera.id,
        cameraName: camera.name,
      });
    }, 2000); // Increased interval to reduce lag

    return () => window.clearInterval(interval);
  }, [camera.id, camera.name]);

  return (
    <div
      className={`bg-gray-800 rounded-lg border-2 overflow-hidden max-w-md mx-auto ${status === "weapon" ? "border-red-500" : "border-gray-700"}`}
    >
      <div className="p-4 bg-gray-900 border-b border-gray-700 flex items-center justify-between gap-4">
        <div>
          <h3 className="text-white font-semibold">{camera.name} Live Feed</h3>
          <p className="text-gray-400 text-sm">{camera.id}</p>
        </div>
        <div className="text-sm font-medium text-white">
          {status === "weapon"
            ? "Weapon Alert"
            : status === "shoplifting"
              ? "Threat detected"
              : "No threat"}
        </div>
      </div>

      <div className="relative aspect-video bg-black">
        <video
          ref={videoRef}
          className="w-full h-full object-cover"
          muted
          playsInline
        />
        {processedImage && (
          <img
            src={processedImage}
            alt="Processed feed"
            className="absolute inset-0 w-full h-full object-cover opacity-90"
          />
        )}
        <div className="absolute bottom-3 left-3 bg-black/70 text-white px-3 py-2 rounded-md text-sm">
          {streamError || labelText}
        </div>
      </div>

      <div className="p-4">
        <p
          className={`font-medium ${status === "weapon" ? "text-red-500" : status === "shoplifting" ? "text-orange-500" : "text-green-500"}`}
        >
          {status === "weapon"
            ? "Weapon class detected over the live feed"
            : status === "shoplifting"
              ? "Possible threat detected"
              : "Live feed is clear"}
        </p>
      </div>
      <canvas ref={canvasRef} className="hidden" />
    </div>
  );
}
