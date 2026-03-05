import { CONFIG } from './config.js';
import { initPoseDetector, detectPoses } from './pose-detector.js';
import { updateTrails, renderTrails, renderRelationalLines } from './trail-renderer.js';

const video = document.getElementById('webcam');
const canvas = document.getElementById('canvas');
const ctx = canvas.getContext('2d');
const status = document.getElementById('status');
const controls = document.getElementById('controls');

let isRunning = false;
let latestResults = null;

async function setupCamera() {
  status.textContent = 'Requesting camera access...';
  const stream = await navigator.mediaDevices.getUserMedia({
    video: { width: { ideal: 1280 }, height: { ideal: 720 }, facingMode: 'user' },
    audio: false,
  });
  video.srcObject = stream;
  await new Promise(resolve => { video.onloadedmetadata = resolve; });
  await video.play();
  return stream;
}

function resizeCanvas() {
  canvas.width = window.innerWidth;
  canvas.height = window.innerHeight;
}

function drawWebcamFeed() {
  if (CONFIG.visual.webcamOpacity <= 0) return;

  ctx.save();
  ctx.globalAlpha = CONFIG.visual.webcamOpacity;

  // Mirror the webcam and scale to fill canvas
  const scale = Math.max(canvas.width / video.videoWidth, canvas.height / video.videoHeight);
  const w = video.videoWidth * scale;
  const h = video.videoHeight * scale;
  const x = (canvas.width - w) / 2;
  const y = (canvas.height - h) / 2;

  // Mirror horizontally so it feels natural
  ctx.translate(canvas.width, 0);
  ctx.scale(-1, 1);
  ctx.drawImage(video, x, y, w, h);
  ctx.restore();
}

function animate(timestamp) {
  if (!isRunning) return;

  // Detect poses
  const results = detectPoses(video, timestamp);
  if (results) {
    latestResults = results;
  }

  // Clear canvas
  ctx.fillStyle = CONFIG.visual.backgroundColor;
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  // Draw webcam feed (faint background)
  drawWebcamFeed();

  // Update and render trails (mirror X to match mirrored webcam)
  ctx.save();
  ctx.translate(canvas.width, 0);
  ctx.scale(-1, 1);
  updateTrails(latestResults, canvas.width, canvas.height);
  renderTrails(ctx);
  renderRelationalLines(ctx, latestResults, canvas.width, canvas.height);
  ctx.restore();

  requestAnimationFrame(animate);
}

// Control panel bindings
function setupControls() {
  const trailLength = document.getElementById('trailLength');
  const lineWidth = document.getElementById('lineWidth');
  const webcamOpacity = document.getElementById('webcamOpacity');
  const glowToggle = document.getElementById('glowToggle');
  const relationalToggle = document.getElementById('relationalToggle');
  const fullscreenBtn = document.getElementById('fullscreenBtn');
  const toggleControlsBtn = document.getElementById('toggleControls');

  trailLength.value = CONFIG.trail.maxHistory;
  lineWidth.value = CONFIG.trail.maxLineWidth;
  webcamOpacity.value = CONFIG.visual.webcamOpacity * 100;
  glowToggle.checked = CONFIG.visual.glowEnabled;
  relationalToggle.checked = CONFIG.relational.enabled;

  trailLength.addEventListener('input', (e) => {
    CONFIG.trail.maxHistory = parseInt(e.target.value);
    document.getElementById('trailLengthVal').textContent = e.target.value;
  });

  lineWidth.addEventListener('input', (e) => {
    CONFIG.trail.maxLineWidth = parseInt(e.target.value);
    document.getElementById('lineWidthVal').textContent = e.target.value;
  });

  webcamOpacity.addEventListener('input', (e) => {
    CONFIG.visual.webcamOpacity = parseInt(e.target.value) / 100;
    document.getElementById('webcamOpacityVal').textContent = e.target.value + '%';
  });

  glowToggle.addEventListener('change', (e) => {
    CONFIG.visual.glowEnabled = e.target.checked;
  });

  relationalToggle.addEventListener('change', (e) => {
    CONFIG.relational.enabled = e.target.checked;
  });

  fullscreenBtn.addEventListener('click', () => {
    if (!document.fullscreenElement) {
      document.documentElement.requestFullscreen();
    } else {
      document.exitFullscreen();
    }
  });

  toggleControlsBtn.addEventListener('click', () => {
    controls.classList.toggle('hidden');
    toggleControlsBtn.textContent = controls.classList.contains('hidden') ? 'Settings' : 'Hide';
  });

  // Keyboard shortcut: F to fullscreen, H to hide controls
  document.addEventListener('keydown', (e) => {
    if (e.key === 'f' || e.key === 'F') {
      if (!document.fullscreenElement) {
        document.documentElement.requestFullscreen();
      } else {
        document.exitFullscreen();
      }
    }
    if (e.key === 'h' || e.key === 'H') {
      controls.classList.toggle('hidden');
      toggleControlsBtn.textContent = controls.classList.contains('hidden') ? 'Settings' : 'Hide';
    }
  });
}

async function init() {
  try {
    resizeCanvas();
    window.addEventListener('resize', resizeCanvas);

    await setupCamera();
    status.textContent = 'Loading pose detection model...';

    await initPoseDetector();
    status.textContent = '';

    setupControls();

    isRunning = true;
    requestAnimationFrame(animate);
  } catch (err) {
    console.error('Initialization error:', err);
    status.textContent = `Error: ${err.message}`;
    status.style.color = '#ff4444';
  }
}

init();
