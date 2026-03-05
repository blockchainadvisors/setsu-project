# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Rhythmic Transmitters — a browser-based motion capture and trail visualisation tool for Eurythmy movement practice. Part of an AHRC-funded research project (CreaTech Frontiers Foundation) with WhatsOn.Agency. Uses MediaPipe PoseLandmarker for real-time multi-person pose detection from webcam feeds, rendering movement trails on a full-screen canvas.

## Running the Application

No build step. Static files served via pm2 + serve on port 8080:
```bash
pm2 start "serve . -l 8080" --name setsu-project --cwd /home/neylaur/setsu-project
pm2 status        # check status
pm2 logs setsu-project  # view logs
pm2 restart setsu-project  # restart
```

**Staging URL:** https://setsu-staging.badev.tools
**Routing:** Cloudflare DNS → LAN reverse proxy (SSL termination) → http://192.168.28.185:8080
**Note:** Server runs plain HTTP; HTTPS is handled by the LAN reverse proxy. Camera access requires HTTPS, which the proxy provides via the domain.

## Architecture

Zero-dependency vanilla JS app (ES Modules loaded via CDN). No bundler, no framework.

- `index.html` — Single page: hidden `<video>`, full-screen `<canvas>`, settings panel with sliders/toggles
- `src/config.js` — All tuneable parameters exported as a mutable `CONFIG` object (trail, visual, color palettes per person, relational lines, MediaPipe settings, landmark group mappings)
- `src/pose-detector.js` — Wraps MediaPipe PoseLandmarker (loaded from CDN `@mediapipe/tasks-vision@0.10.18`). Exports `initPoseDetector()` and `detectPoses(video, timestamp)`. Runs in VIDEO mode with GPU delegate.
- `src/trail-renderer.js` — Maintains per-person, per-body-group position history arrays. `updateTrails()` accumulates positions and fades old points. `renderTrails()` draws velocity-scaled, glow-enabled bezier curves. `renderRelationalLines()` draws proximity-based connections between multiple detected people.
- `src/main.js` — Entry point. Sets up camera (`getUserMedia`), initialises pose detector, runs `requestAnimationFrame` loop (webcam draw → pose detect → trail update → render). Binds settings UI controls to `CONFIG`. Keyboard shortcuts: F=fullscreen, H=toggle settings.

**Data flow:** Camera → hidden video element → MediaPipe detectForVideo → landmarks → trail history arrays → canvas rendering (mirrored X to match webcam mirror).

## Key Conventions

- All config is in `src/config.js` — add new parameters there, not inline
- MediaPipe landmarks are 0-32 (33 points); grouped by body region in `CONFIG.landmarkGroups`
- Canvas is mirrored horizontally to match the webcam feed
- Color palettes are per-person (`person0`, `person1`) with warm tones for upper body, cool for lower
- Supports up to 2 people currently (`CONFIG.mediapipe.numPoses: 2`)

## Document Generation

`generate_docs.py` creates client-facing .docx files (PRD and Costing) using python-docx:
```bash
python3 generate_docs.py
```

## Project Roadmap (for context)

Phase 1 (current scope): Multi-camera data acquisition — expand from single-camera visualisation to 5-camera capture with session recording, JSONL landmark export, and ZIP bundling.
Phase 2 (stretch): Camera calibration + 3D triangulation via Caliscope.
Phase 3 (future): Artistic visualisation from 3D data.
