import { CONFIG } from './config.js';

const { PoseLandmarker, FilesetResolver } = await import(
  'https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.18/vision_bundle.mjs'
);

let poseLandmarker = null;
let lastTimestamp = -1;

export async function initPoseDetector() {
  const vision = await FilesetResolver.forVisionTasks(
    'https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.18/wasm'
  );

  poseLandmarker = await PoseLandmarker.createFromOptions(vision, {
    baseOptions: {
      modelAssetPath: CONFIG.mediapipe.modelPath,
      delegate: CONFIG.mediapipe.delegate,
    },
    runningMode: 'VIDEO',
    numPoses: CONFIG.mediapipe.numPoses,
    minPoseDetectionConfidence: CONFIG.mediapipe.minDetectionConfidence,
    minTrackingConfidence: CONFIG.mediapipe.minTrackingConfidence,
    minPosePresenceConfidence: CONFIG.mediapipe.minPresenceConfidence,
  });

  return poseLandmarker;
}

export function detectPoses(videoElement, timestamp) {
  if (!poseLandmarker) return null;

  // MediaPipe requires strictly increasing timestamps
  if (timestamp <= lastTimestamp) {
    timestamp = lastTimestamp + 1;
  }
  lastTimestamp = timestamp;

  try {
    return poseLandmarker.detectForVideo(videoElement, Math.round(timestamp));
  } catch (e) {
    console.warn('Pose detection error:', e);
    return null;
  }
}
