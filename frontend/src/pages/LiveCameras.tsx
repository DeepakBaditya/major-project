import { useEffect, useRef, useState } from "react";
import { io, Socket } from "socket.io-client";
import CameraCard from "../components/CameraCard";
import { useDetection } from "../contexts/DetectionContext";
import { useAuth } from "../contexts/AuthContext";
import { Camera } from "../types";
import { Signal } from "lucide-react";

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

interface DetectionPayload {
  cameraId: string;
  alertType?: string;
  inferenceTimeMs?: number;
  detections?: DetectionBox[];
}

interface AlertPayload {
  id: string;
  cameraId: string;
  cameraName: string;
  type: string;
  timestamp: string;
}

interface ErrorPayload {
  message: string;
}

export default function LiveCameras() {
  const { cameras, updateCameraStatus, addAlert } = useDetection();
  const { user } = useAuth();
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const modalVideoRef = useRef<HTMLVideoElement | null>(null);
  const canvasRef = useRef<HTMLCanvasElement>(document.createElement("canvas"));
  const overlayCanvasRef = useRef<HTMLCanvasElement>(
    document.createElement("canvas"),
  );
  const modalOverlayCanvasRef = useRef<HTMLCanvasElement>(
    document.createElement("canvas"),
  );
  const streamRef = useRef<MediaStream | null>(null);
  const socketRef = useRef<Socket | null>(null);
  const [connectionStatus, setConnectionStatus] = useState("connecting");
  const [inferenceMs, setInferenceMs] = useState<number | null>(null);
  const [detections, setDetections] = useState<DetectionBox[]>([]);
  const lastBeepAtRef = useRef<number>(0);
  const selectedCameraId = CAMERA_ID;
  const [focusedCamera, setFocusedCamera] = useState<Camera | null>(null);

  useEffect(() => {
    const playBeep = (isWeapon: boolean) => {
      const now = Date.now();
      if (now - lastBeepAtRef.current < 1000) return;
      lastBeepAtRef.current = now;

      const AudioCtx = window.AudioContext || (window as typeof window & { webkitAudioContext?: typeof AudioContext }).webkitAudioContext;
      if (!AudioCtx) return;
      const ctx = new AudioCtx();
      const oscillator = ctx.createOscillator();
      const gain = ctx.createGain();
      oscillator.type = "sine";
      oscillator.frequency.value = isWeapon ? 900 : 700;
      gain.gain.value = 0.08;
      oscillator.connect(gain);
      gain.connect(ctx.destination);
      oscillator.start();
      oscillator.stop(ctx.currentTime + 0.18);
      oscillator.onended = () => {
        ctx.close();
      };
    };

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

    socket.on("detection", (payload: DetectionPayload) => {
      let detectionStatus: Camera["detectionStatus"] = "no-threat";

      if (payload.alertType === "weapon") {
        detectionStatus = "weapon";
        playBeep(true);
      } else if (payload.alertType === "shoplifting") {
        detectionStatus = "shoplifting";
        playBeep(false);
      }

      updateCameraStatus(payload.cameraId, detectionStatus);
      setInferenceMs(payload.inferenceTimeMs ?? null);
      setDetections(payload.detections || []);
    });

    socket.on("alert", (alert: AlertPayload) => {
      addAlert({
        id: alert.id,
        cameraId: alert.cameraId,
        cameraName: alert.cameraName,
        type: alert.type,
        timestamp: alert.timestamp,
      });
    });

    socket.on("error", (error: ErrorPayload) => {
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
        streamRef.current = stream;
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
    const stream = streamRef.current;
    if (!stream) return;

    if (videoRef.current) {
      videoRef.current.srcObject = stream;
    }
    if (modalVideoRef.current) {
      modalVideoRef.current.srcObject = stream;
    }
  }, [focusedCamera]);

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
        userEmail: user?.email,
        image,
      });
    }, 250);

    return () => {
      window.clearInterval(interval);
    };
  }, [user?.email]);

  useEffect(() => {
    const drawDetections = (
      overlayCanvas: HTMLCanvasElement | null,
      video: HTMLVideoElement | null,
    ) => {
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
        } else if (box.label.toLowerCase().includes("shoplifting")) {
          color = "orange";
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
    };

    drawDetections(overlayCanvasRef.current, videoRef.current);
    drawDetections(modalOverlayCanvasRef.current, modalVideoRef.current);
  }, [detections]);

  const handleCameraFocus = (camera: Camera) => {
    setFocusedCamera(camera);
  };

  const handleCloseFocus = () => {
    setFocusedCamera(null);
  };

  return (
    <div className="flex flex-col gap-4 p-4">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-white">Live CCTV Monitor</h1>
          <p className="text-sm text-gray-400">
            Multi-camera real-time surveillance
          </p>
        </div>
        <div className="text-right">
          <p className="text-sm text-gray-300">
            Socket:{" "}
            <span
              className={`font-semibold ${
                connectionStatus === "connected"
                  ? "text-green-400"
                  : "text-red-400"
              }`}
            >
              {connectionStatus}
            </span>
          </p>
          {inferenceMs !== null && (
            <p className="text-sm text-gray-300">
              Inference:{" "}
              <span className="font-semibold text-white">{inferenceMs}ms</span>
            </p>
          )}
        </div>
      </div>

      {/* CCTV Grid - 2x2 layout */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {cameras.map((camera) => (
          <div
            key={camera.id}
            className="relative group cursor-pointer"
            onClick={() => handleCameraFocus(camera)}
          >
            {camera.id === selectedCameraId ? (
              /* Active camera with live stream */
              <div className="relative rounded border-2 border-blue-500 overflow-hidden bg-black aspect-video shadow-lg">
                <video
                  ref={videoRef}
                  autoPlay
                  playsInline
                  muted
                  className="w-full h-full object-cover bg-black"
                />
                <canvas
                  ref={overlayCanvasRef}
                  className="absolute top-0 left-0 w-full h-full pointer-events-none"
                />
                <div className="absolute top-2 left-2 bg-black/70 text-white px-2 py-1 text-xs rounded font-bold">
                  🔴 LIVE
                </div>
              </div>
            ) : (
              /* Static camera card */
              <CameraCard camera={camera} />
            )}

            {/* Camera label overlay */}
            {camera.id === selectedCameraId && (
              <div className="absolute bottom-2 left-2 right-2 bg-black/70 text-white px-3 py-2 rounded text-sm font-semibold">
                {camera.name} (Active)
              </div>
            )}
          </div>
        ))}
      </div>

      {/* Focused Camera Modal */}
      {focusedCamera && (
        <div
          className="fixed inset-0 bg-black/80 flex items-center justify-center z-50"
          onClick={handleCloseFocus}
        >
          <div
            className="relative max-w-4xl max-h-[80vh] w-full mx-4"
            onClick={(e) => e.stopPropagation()}
          >
            {focusedCamera.id === selectedCameraId ? (
              /* Focused live camera */
              <div className="relative rounded border-2 border-blue-500 overflow-hidden bg-black aspect-video shadow-2xl">
                <video
                  ref={modalVideoRef}
                  autoPlay
                  playsInline
                  muted
                  className="w-full h-full object-cover bg-black"
                />
                <canvas
                  ref={modalOverlayCanvasRef}
                  className="absolute top-0 left-0 w-full h-full pointer-events-none"
                />
                <div className="absolute top-4 left-4 bg-black/70 text-white px-3 py-2 text-sm rounded font-bold">
                  🔴 LIVE - {focusedCamera.name}
                </div>
              </div>
            ) : (
              /* Focused static camera */
              <div className="relative rounded border-2 border-gray-600 overflow-hidden bg-black aspect-video shadow-2xl">
                <div className="absolute top-4 left-4 right-4 bg-black/60 text-white px-3 py-2 rounded text-sm font-semibold flex items-center justify-between z-10">
                  <span>{focusedCamera.name}</span>
                  <span className="text-xs opacity-75">{focusedCamera.id}</span>
                </div>
                <div className="flex-1 bg-gray-950 flex items-center justify-center h-full">
                  <Signal size={64} className="text-gray-700" />
                </div>
                <div className="absolute bottom-4 left-4 right-4 bg-black/70 text-white px-3 py-2 rounded text-sm font-semibold">
                  {focusedCamera.detectionStatus === "weapon"
                    ? "⚠ Weapon Detected"
                    : focusedCamera.detectionStatus === "shoplifting"
                      ? "⚠ Shoplifting Detected"
                      : "✓ All Clear"}
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
