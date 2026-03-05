import { CONFIG } from './config.js';

// Per-person, per-group position history: histories[personIndex][groupName] = [{x, y, alpha}]
const histories = [];

export function updateTrails(results, canvasWidth, canvasHeight) {
  if (!results || !results.landmarks || results.landmarks.length === 0) {
    // Fade existing trails even when no detection
    for (const person of histories) {
      for (const group of Object.values(person)) {
        for (const point of group) {
          point.alpha -= CONFIG.trail.fadeSpeed;
        }
      }
    }
    return;
  }

  // Ensure histories array matches detected people
  while (histories.length < results.landmarks.length) {
    histories.push({});
  }

  for (let pIdx = 0; pIdx < results.landmarks.length; pIdx++) {
    const landmarks = results.landmarks[pIdx];
    const person = histories[pIdx];

    for (const [groupName, indices] of Object.entries(CONFIG.landmarkGroups)) {
      if (!person[groupName]) person[groupName] = [];

      // Average position of landmarks in this group
      let sumX = 0, sumY = 0, count = 0;
      for (const idx of indices) {
        if (landmarks[idx] && landmarks[idx].visibility > 0.5) {
          sumX += landmarks[idx].x * canvasWidth;
          sumY += landmarks[idx].y * canvasHeight;
          count++;
        }
      }

      if (count === 0) continue;

      const x = sumX / count;
      const y = sumY / count;
      const history = person[groupName];

      // Calculate velocity from previous point
      let velocity = 0;
      if (history.length > 0) {
        const prev = history[history.length - 1];
        const dx = x - prev.x;
        const dy = y - prev.y;
        velocity = Math.sqrt(dx * dx + dy * dy);
      }

      history.push({ x, y, alpha: 1.0, velocity });

      // Trim to max history length
      if (history.length > CONFIG.trail.maxHistory) {
        history.shift();
      }
    }
  }

  // Fade all points
  for (const person of histories) {
    for (const group of Object.values(person)) {
      for (const point of group) {
        point.alpha -= CONFIG.trail.fadeSpeed;
      }
      // Remove fully faded points
      while (group.length > 0 && group[0].alpha <= 0) {
        group.shift();
      }
    }
  }
}

export function renderTrails(ctx) {
  const { trail, visual } = CONFIG;

  ctx.save();
  if (visual.compositeMode) {
    ctx.globalCompositeOperation = visual.compositeMode;
  }

  for (let pIdx = 0; pIdx < histories.length; pIdx++) {
    const person = histories[pIdx];
    const colorKey = `person${pIdx}`;
    const palette = CONFIG.colors[colorKey] || CONFIG.colors.person0;

    for (const [groupName, history] of Object.entries(person)) {
      if (history.length < 2) continue;

      const baseColor = palette[groupName] || '#FFFFFF';
      const rgb = hexToRgb(baseColor);

      // Draw trail as connected segments with varying width and alpha
      for (let i = 1; i < history.length; i++) {
        const prev = history[i - 1];
        const curr = history[i];

        const alpha = Math.max(0, Math.min(1, curr.alpha));
        if (alpha <= 0) continue;

        // Line width scales with velocity
        const velocityFactor = Math.min(curr.velocity * trail.velocityScale, 1);
        const lineWidth = trail.minLineWidth +
          (trail.maxLineWidth - trail.minLineWidth) * velocityFactor;

        ctx.beginPath();
        ctx.strokeStyle = `rgba(${rgb.r}, ${rgb.g}, ${rgb.b}, ${alpha})`;
        ctx.lineWidth = lineWidth;
        ctx.lineCap = 'round';
        ctx.lineJoin = 'round';

        if (visual.glowEnabled) {
          ctx.shadowColor = baseColor;
          ctx.shadowBlur = visual.glowBlur * alpha;
        }

        // Use quadratic curve through midpoints for smoothness
        if (i >= 2) {
          const prevPrev = history[i - 2];
          const cpX = prev.x;
          const cpY = prev.y;
          ctx.moveTo(
            (prevPrev.x + prev.x) / 2,
            (prevPrev.y + prev.y) / 2
          );
          ctx.quadraticCurveTo(cpX, cpY, (prev.x + curr.x) / 2, (prev.y + curr.y) / 2);
        } else {
          ctx.moveTo(prev.x, prev.y);
          ctx.lineTo(curr.x, curr.y);
        }

        ctx.stroke();
      }
    }
  }

  ctx.restore();
}

export function renderRelationalLines(ctx, results, canvasWidth, canvasHeight) {
  if (!CONFIG.relational.enabled) return;
  if (!results || !results.landmarks || results.landmarks.length < 2) return;

  const { relational } = CONFIG;

  ctx.save();
  ctx.globalCompositeOperation = 'lighter';

  // Draw connections between corresponding joints of different people
  const jointPairs = [
    [15, 16], // wrists
    [11, 12], // shoulders
    [0, 0],   // heads
  ];

  for (let p1 = 0; p1 < results.landmarks.length - 1; p1++) {
    for (let p2 = p1 + 1; p2 < results.landmarks.length; p2++) {
      for (const [idx1, idx2] of jointPairs) {
        const lm1_a = results.landmarks[p1][idx1];
        const lm1_b = results.landmarks[p1][idx2];
        const lm2_a = results.landmarks[p2][idx1];
        const lm2_b = results.landmarks[p2][idx2];

        if (!lm1_a || !lm2_a) continue;

        // Left side connections
        drawRelationalLine(ctx, canvasWidth, canvasHeight, lm1_a, lm2_a, relational);
        // Right side connections (if different from left)
        if (idx1 !== idx2) {
          drawRelationalLine(ctx, canvasWidth, canvasHeight, lm1_b, lm2_b, relational);
        }
      }
    }
  }

  ctx.restore();
}

function drawRelationalLine(ctx, cw, ch, lm1, lm2, config) {
  const x1 = lm1.x * cw, y1 = lm1.y * ch;
  const x2 = lm2.x * cw, y2 = lm2.y * ch;

  const dist = Math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2);
  if (dist > config.maxDistance) return;

  const proximity = 1 - (dist / config.maxDistance);
  const alpha = proximity * config.opacity;

  ctx.beginPath();
  ctx.strokeStyle = `rgba(255, 255, 255, ${alpha})`;
  ctx.lineWidth = config.lineWidth;
  ctx.moveTo(x1, y1);
  ctx.lineTo(x2, y2);
  ctx.stroke();
}

function hexToRgb(hex) {
  const result = /^#?([a-f\d]{2})([a-f\d]{2})([a-f\d]{2})$/i.exec(hex);
  return result ? {
    r: parseInt(result[1], 16),
    g: parseInt(result[2], 16),
    b: parseInt(result[3], 16),
  } : { r: 255, g: 255, b: 255 };
}
