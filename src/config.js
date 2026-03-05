export const CONFIG = {
  // Trail settings
  trail: {
    maxHistory: 120,       // frames of position history (~2s at 60fps)
    fadeSpeed: 0.015,       // alpha reduction per frame for trail fade
    minLineWidth: 1,
    maxLineWidth: 8,
    velocityScale: 0.15,   // how much velocity affects line width
    smoothing: 0.4,        // bezier curve smoothing factor (0-1)
  },

  // Visual settings
  visual: {
    backgroundColor: '#000000',
    webcamOpacity: 0.15,   // how visible the webcam feed is (0-1)
    glowEnabled: true,
    glowBlur: 12,          // px blur for glow effect
    compositeMode: 'lighter', // blend mode for overlapping trails
  },

  // Color palettes per body region
  // Warm tones for upper body (expressive), cool tones for lower body (grounding)
  colors: {
    // Person 1
    person0: {
      leftHand:    '#FF6B35', // warm orange
      rightHand:   '#FFB347', // golden
      leftElbow:   '#FF8C69', // salmon
      rightElbow:  '#FFA07A', // light salmon
      leftShoulder:'#E8575A', // rose
      rightShoulder:'#F08080',// light coral
      head:        '#FFD700', // gold
      torso:       '#CD853F', // peru
      leftHip:     '#7B68EE', // medium slate blue
      rightHip:    '#6A5ACD', // slate blue
      leftKnee:    '#4169E1', // royal blue
      rightKnee:   '#4682B4', // steel blue
      leftFoot:    '#00CED1', // dark turquoise
      rightFoot:   '#20B2AA', // light sea green
    },
    // Person 2
    person1: {
      leftHand:    '#E040FB', // purple-pink
      rightHand:   '#CE93D8', // light purple
      leftElbow:   '#BA68C8', // medium purple
      rightElbow:  '#AB47BC', // purple
      leftShoulder:'#9C27B0', // deep purple
      rightShoulder:'#8E24AA',
      head:        '#F48FB1', // pink
      torso:       '#AD1457', // dark pink
      leftHip:     '#26C6DA', // cyan
      rightHip:    '#00ACC1', // dark cyan
      leftKnee:    '#00897B', // teal
      rightKnee:   '#00796B', // dark teal
      leftFoot:    '#66BB6A', // green
      rightFoot:   '#43A047', // dark green
    },
  },

  // Relational visualization
  relational: {
    enabled: true,
    maxDistance: 400,        // px - beyond this, connection lines disappear
    lineWidth: 1.5,
    opacity: 0.3,
    color: '#FFFFFF',
  },

  // MediaPipe settings
  mediapipe: {
    modelPath: 'https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_full/float16/1/pose_landmarker_full.task',
    numPoses: 2,
    minDetectionConfidence: 0.5,
    minTrackingConfidence: 0.5,
    minPresenceConfidence: 0.5,
    delegate: 'GPU',
  },

  // Landmark groups - maps landmark indices to named joints
  // MediaPipe Pose has 33 landmarks per person
  landmarkGroups: {
    head:          [0],       // nose
    leftShoulder:  [11],
    rightShoulder: [12],
    leftElbow:     [13],
    rightElbow:    [14],
    leftHand:      [15, 17, 19], // wrist + pinky + index
    rightHand:     [16, 18, 20],
    torso:         [11, 12, 23, 24], // shoulders + hips midpoint
    leftHip:       [23],
    rightHip:      [24],
    leftKnee:      [25],
    rightKnee:     [26],
    leftFoot:      [27, 29, 31], // ankle + heel + toe
    rightFoot:     [28, 30, 32],
  },
};
