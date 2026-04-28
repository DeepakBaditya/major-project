import { useEffect, useMemo, useRef, useState } from "react";
import { io, Socket } from "socket.io-client";
import CameraCard from "../components/CameraCard";
import { useDetection } from "../contexts/DetectionContext";
import { Camera } from "../types";

const BACKEND_URL = import.meta.env.VITE_BACKEND_URL || "http://localhost:8000";
const CAMERA_ID = "cam-001";
const CAMERA_NAME = "Main Entrance";

interface DetectionBox {
  x1: number;
  y1: number;
  x2: number;
  y2: number;
  confidence: number;
  classId: number;
  label: string;
}

export default function LiveCameras() {
  const { cameras, updateCameraStatus, addAlert } = useDetection();
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const canvasRef = useRef<HTMLCanvasElement>(document.createElement("canvas"));
  const overlayCanvasRef = useRef<HTMLCanvasElement>(
    document.createElement("canvas"),
  );
  const socketRef = useRef<Socket | null>(null);
  const [connectionStatus, setConnectionStatus] = useState("connecting");
  const [inferenceMs, setInferenceMs] = useState<number | null>(null);
  const [detections, setDetections] = useState<DetectionBox[]>([]);

  useEffect(() => {
    const socket = io(BACKEND_URL, {
      transports: ["websocket"],
      reconnectionAttempts: 3,
    });

    socketRef.current = socket;

    socket.on("connect", () => {
      setConnectionStatus("connected");
    });

    socket.on("disconnect", () => {
      setConnectionStatus("disconnected");
    });

    socket.on("detection", (payload: any) => {
      const detectionStatus =
        payload.alertType === "weapon" ? "weapon" : "no-threat";
      updateCameraStatus(payload.cameraId, detectionStatus);
      setInferenceMs(payload.inferenceTimeMs ?? null);
      setDetections(payload.detections || []);
    });

    socket.on("alert", (alert: any) => {
      addAlert({
        id: alert.id,
        cameraId: alert.cameraId,
        cameraName: alert.cameraName,
        type: alert.type,
        timestamp: alert.timestamp,
      });
    });

    socket.on("error", (error: any) => {
      console.error("Socket error:", error);
    });

    return () => {
      socket.disconnect();
    };
  }, [updateCameraStatus, addAlert]);

  useEffect(() => {
    async function startCamera() {
      try {
        const stream = await navigator.mediaDevices.getUserMedia({
          video: true,
          audio: false,
        });
        if (videoRef.current) {
          videoRef.current.srcObject = stream;
        }
      } catch (error) {
        console.error("Unable to access camera", error);
      }
    }
    startCamera();
  }, []);

  useEffect(() => {
    const interval = window.setInterval(() => {
      const socket = socketRef.current;
      const video = videoRef.current;
      if (!socket || socket.disconnected || !video || video.readyState !== 4) {
        return;
      }

      const canvas = canvasRef.current;
      canvas.width = video.videoWidth;
      canvas.height = video.videoHeight;
      const ctx = canvas.getContext("2d");
      if (!ctx) {
        return;
      }

      ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
      const image = canvas.toDataURL("image/jpeg", 0.7);
      socket.emit("frame", {
        cameraId: CAMERA_ID,
        cameraName: CAMERA_NAME,
        image,
      });
    }, 250);

    return () => {
      window.clearInterval(interval);
    };
  }, []);

  useEffect(() => {
    const overlayCanvas = overlayCanvasRef.current;
    const video = videoRef.current;
    if (!video || !overlayCanvas) return;

    const ctx = overlayCanvas.getContext("2d");
    if (!ctx) return;

    overlayCanvas.width = video.videoWidth;
    overlayCanvas.height = video.videoHeight;

    ctx.clearRect(0, 0, overlayCanvas.width, overlayCanvas.height);

    detections.forEach((box) => {
      let color = "blue"; // default
      if (box.label.toLowerCase().includes("weapon")) {
        color = "red";
      } else if (box.label.toLowerCase().includes("person")) {
        color = "green";
      }

      ctx.strokeStyle = color;
      ctx.lineWidth = 3;
      ctx.strokeRect(box.x1, box.y1, box.x2 - box.x1, box.y2 - box.y1);

      ctx.fillStyle = color;
      ctx.font = "16px Arial";
      const label = `${box.label} ${Math.round(box.confidence * 100)}%`;
      const textWidth = ctx.measureText(label).width;
      ctx.fillRect(box.x1, box.y1 - 20, textWidth + 10, 20);
      ctx.fillStyle = "white";
      ctx.fillText(label, box.x1 + 5, box.y1 - 5);
    });
  }, [detections]);

  return (
    <div>
      <div className="flex flex-col gap-6">
        <div className="flex flex-col gap-4">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-white">Live Cameras</h1>
              <p className="text-sm text-gray-400">
                Streaming live frames to the backend for real-time YOLOv8
                detection.
              </p>
            </div>
            <div className="text-right">
              <p className="text-sm text-gray-300">
                Socket status:{" "}
                <span className="font-semibold text-white">
                  {connectionStatus}
                </span>
              </p>
              {inferenceMs !== null && (
                <p className="text-sm text-gray-300">
                  Last inference:{" "}
                  <span className="font-semibold text-white">
                    {inferenceMs} ms
                  </span>
                </p>
              )}
            </div>
          </div>

          <div className="relative rounded-lg border-4 border-gray-600 overflow-hidden bg-black shadow-lg">
            <video
              ref={videoRef}
              autoPlay
              playsInline
              muted
              className="w-full aspect-video object-cover bg-black"
            />
            <canvas
              ref={overlayCanvasRef}
              className="absolute top-0 left-0 w-full h-full pointer-events-none"
            />
            <div className="absolute top-2 left-2 bg-black/70 text-white px-2 py-1 text-xs rounded">
              LIVE - {CAMERA_NAME}
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {cameras.map((camera) => (
            <CameraCard key={camera.id} camera={camera} />
          ))}
        </div>
      </div>
    </div>
  );
}
