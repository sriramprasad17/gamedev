import { useEffect, useRef } from 'react';

/**
 * Minimal monochrome gaming-inspired animated canvas background.
 * Features:
 * - Perspective scrolling wireframe terrain grid along the bottom horizon
 * - Floating geometric game primitives (wireframe cubes, diamonds, reticles, pixel crosses)
 * - Subtle drifting ambient pixel particles with delicate proximity tether lines
 * - Gentle cursor parallax depth
 * - Honors `prefers-reduced-motion: reduce`
 */
export function GamingBackground() {
  const canvasRef = useRef(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const prefersReduced =
      window.matchMedia &&
      window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    let rafId = 0;
    let width = window.innerWidth;
    let height = window.innerHeight;
    let dpr = Math.min(window.devicePixelRatio || 1, 2);

    const pointer = { x: 0, y: 0, targetX: 0, targetY: 0 };

    const resize = () => {
      width = window.innerWidth;
      height = window.innerHeight;
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = Math.floor(width * dpr);
      canvas.height = Math.floor(height * dpr);
      canvas.style.width = `${width}px`;
      canvas.style.height = `${height}px`;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    };
    resize();

    const onMouseMove = (e) => {
      pointer.targetX = (e.clientX / width - 0.5) * 2;
      pointer.targetY = (e.clientY / height - 0.5) * 2;
    };
    window.addEventListener('resize', resize);
    window.addEventListener('mousemove', onMouseMove, { passive: true });

    // Ambient floating pixel/node particles
    const PARTICLE_COUNT = 52;
    const particles = Array.from({ length: PARTICLE_COUNT }, () => ({
      x: Math.random() * width,
      y: Math.random() * height,
      vx: (Math.random() - 0.5) * 0.32,
      vy: -0.2 - Math.random() * 0.32,
      size: Math.random() > 0.65 ? 3.2 : 2,
      alpha: 0.38 + Math.random() * 0.45,
      isSquare: Math.random() > 0.4,
    }));

    // Floating wireframe gaming shapes (cubes, diamonds, HUD reticles, crosses)
    const shapeTypes = ['cube', 'diamond', 'cross', 'reticle'];
    const shapes = Array.from({ length: 16 }, (_, idx) => ({
      type: shapeTypes[idx % shapeTypes.length],
      x: Math.random() * width,
      y: Math.random() * (height * 0.88),
      size: 18 + Math.random() * 26,
      vx: (Math.random() - 0.5) * 0.24,
      vy: (Math.random() - 0.5) * 0.2,
      angle: Math.random() * Math.PI * 2,
      rotSpeed: (Math.random() - 0.5) * 0.009,
      alpha: 0.28 + Math.random() * 0.32,
      depth: 0.4 + Math.random() * 0.8,
    }));

    const drawPerspectiveGrid = (time) => {
      const horizonY = height * 0.62 + pointer.y * 10;
      const centerX = width * 0.5 + pointer.x * 24;
      const gridBottom = height + 40;
      const gridHeight = gridBottom - horizonY;

      ctx.save();
      // Crisp horizon glow line
      const horizonGrad = ctx.createLinearGradient(0, horizonY, width, horizonY);
      horizonGrad.addColorStop(0, 'rgba(255,255,255,0)');
      horizonGrad.addColorStop(0.5, 'rgba(255,255,255,0.58)');
      horizonGrad.addColorStop(1, 'rgba(255,255,255,0)');
      ctx.strokeStyle = horizonGrad;
      ctx.lineWidth = 1.4;
      ctx.beginPath();
      ctx.moveTo(0, horizonY);
      ctx.lineTo(width, horizonY);
      ctx.stroke();

      // Horizontal scrolling depth lines
      const rows = 14;
      const scroll = (time * 0.00045) % 1;
      for (let i = 0; i < rows; i++) {
        const t = (i + scroll) / rows;
        const eased = t * t; // perspective foreshortening
        const y = horizonY + eased * gridHeight;
        const alpha = Math.min(0.52, eased * 0.54 + 0.05);
        ctx.strokeStyle = `rgba(255, 255, 255, ${alpha.toFixed(3)})`;
        ctx.lineWidth = eased > 0.65 ? 1.35 : 0.95;
        ctx.beginPath();
        ctx.moveTo(0, y);
        ctx.lineTo(width, y);
        ctx.stroke();
      }

      // Radiating perspective vertical lines
      const cols = 16;
      const spreadBottom = width * 1.9;
      for (let i = -cols / 2; i <= cols / 2; i++) {
        const norm = i / (cols / 2);
        const topX = centerX + norm * width * 0.14;
        const botX = centerX + norm * spreadBottom * 0.5;
        const lineGrad = ctx.createLinearGradient(topX, horizonY, botX, gridBottom);
        lineGrad.addColorStop(0, 'rgba(255,255,255,0.06)');
        lineGrad.addColorStop(0.35, 'rgba(255,255,255,0.28)');
        lineGrad.addColorStop(1, 'rgba(255,255,255,0.48)');
        ctx.strokeStyle = lineGrad;
        ctx.lineWidth = 1.05;
        ctx.beginPath();
        ctx.moveTo(topX, horizonY);
        ctx.lineTo(botX, gridBottom);
        ctx.stroke();
      }

      ctx.restore();
    };

    const drawWireCube = (s) => {
      const r = s.size * 0.5;
      const off = r * 0.42;
      ctx.strokeRect(-r, -r, s.size, s.size);
      ctx.strokeRect(-r + off, -r - off, s.size, s.size);
      ctx.beginPath();
      ctx.moveTo(-r, -r);
      ctx.lineTo(-r + off, -r - off);
      ctx.moveTo(r, -r);
      ctx.lineTo(r + off, -r - off);
      ctx.moveTo(-r, r);
      ctx.lineTo(-r + off, r - off);
      ctx.moveTo(r, r);
      ctx.lineTo(r + off, r - off);
      ctx.stroke();
    };

    const drawShape = (s) => {
      const px = s.x + pointer.x * 16 * s.depth;
      const py = s.y + pointer.y * 10 * s.depth;
      ctx.save();
      ctx.translate(px, py);
      ctx.rotate(s.angle);
      ctx.strokeStyle = `rgba(255, 255, 255, ${s.alpha.toFixed(3)})`;
      ctx.lineWidth = 1.45;

      if (s.type === 'cube') {
        drawWireCube(s);
      } else if (s.type === 'diamond') {
        const r = s.size * 0.58;
        ctx.beginPath();
        ctx.moveTo(0, -r);
        ctx.lineTo(r, 0);
        ctx.lineTo(0, r);
        ctx.lineTo(-r, 0);
        ctx.closePath();
        ctx.stroke();
        // Inner cross facet
        ctx.beginPath();
        ctx.moveTo(0, -r * 0.48);
        ctx.lineTo(r * 0.48, 0);
        ctx.lineTo(0, r * 0.48);
        ctx.lineTo(-r * 0.48, 0);
        ctx.closePath();
        ctx.stroke();
      } else if (s.type === 'cross') {
        const r = s.size * 0.42;
        const w = Math.max(2.5, r * 0.28);
        ctx.beginPath();
        ctx.moveTo(-w, -r);
        ctx.lineTo(w, -r);
        ctx.lineTo(w, -w);
        ctx.lineTo(r, -w);
        ctx.lineTo(r, w);
        ctx.lineTo(w, w);
        ctx.lineTo(w, r);
        ctx.lineTo(-w, r);
        ctx.lineTo(-w, w);
        ctx.lineTo(-r, w);
        ctx.lineTo(-r, -w);
        ctx.lineTo(-w, -w);
        ctx.closePath();
        ctx.stroke();
      } else {
        // Minimal targeting reticle / HUD bracket
        const r = s.size * 0.55;
        const b = r * 0.45;
        ctx.beginPath();
        // Top-left
        ctx.moveTo(-r, -r + b); ctx.lineTo(-r, -r); ctx.lineTo(-r + b, -r);
        // Top-right
        ctx.moveTo(r - b, -r); ctx.lineTo(r, -r); ctx.lineTo(r, -r + b);
        // Bottom-right
        ctx.moveTo(r, r - b); ctx.lineTo(r, r); ctx.lineTo(r - b, r);
        // Bottom-left
        ctx.moveTo(-r + b, r); ctx.lineTo(-r, r); ctx.lineTo(-r, r - b);
        ctx.stroke();
        // Center dot
        ctx.fillStyle = `rgba(255,255,255,${(s.alpha * 1.4).toFixed(3)})`;
        ctx.fillRect(-1.2, -1.2, 2.4, 2.4);
      }

      ctx.restore();
    };

    const drawParticles = () => {
      // Subtle node connection lines
      const maxDist = 115;
      for (let i = 0; i < particles.length; i++) {
        const a = particles[i];
        for (let j = i + 1; j < particles.length; j++) {
          const b = particles[j];
          const dx = a.x - b.x;
          const dy = a.y - b.y;
          const dist = Math.hypot(dx, dy);
          if (dist < maxDist) {
            const alpha = (1 - dist / maxDist) * 0.24;
            ctx.strokeStyle = `rgba(255, 255, 255, ${alpha.toFixed(3)})`;
            ctx.lineWidth = 0.9;
            ctx.beginPath();
            ctx.moveTo(a.x, a.y);
            ctx.lineTo(b.x, b.y);
            ctx.stroke();
          }
        }
      }

      for (const p of particles) {
        ctx.fillStyle = `rgba(255, 255, 255, ${p.alpha.toFixed(3)})`;
        if (p.isSquare) {
          ctx.fillRect(p.x, p.y, p.size, p.size);
        } else {
          ctx.beginPath();
          ctx.arc(p.x, p.y, p.size * 0.55, 0, Math.PI * 2);
          ctx.fill();
        }
      }
    };

    const renderFrame = (time) => {
      // Smooth cursor easing
      pointer.x += (pointer.targetX - pointer.x) * 0.04;
      pointer.y += (pointer.targetY - pointer.y) * 0.04;

      ctx.clearRect(0, 0, width, height);

      drawPerspectiveGrid(time);
      drawParticles();
      for (const s of shapes) drawShape(s);

      // Update positions if animating
      if (!prefersReduced) {
        for (const p of particles) {
          p.x += p.vx;
          p.y += p.vy;
          if (p.y < -10) {
            p.y = height + 10;
            p.x = Math.random() * width;
          }
          if (p.x < -10) p.x = width + 10;
          if (p.x > width + 10) p.x = -10;
        }

        for (const s of shapes) {
          s.x += s.vx;
          s.y += s.vy;
          s.angle += s.rotSpeed;
          if (s.x < -50) s.x = width + 50;
          if (s.x > width + 50) s.x = -50;
          if (s.y < -50) s.y = height * 0.9;
          if (s.y > height * 0.9 + 50) s.y = -40;
        }

        rafId = requestAnimationFrame(renderFrame);
      }
    };

    // Draw first frame immediately; loop only when motion is allowed
    renderFrame(performance.now());

    return () => {
      cancelAnimationFrame(rafId);
      window.removeEventListener('resize', resize);
      window.removeEventListener('mousemove', onMouseMove);
    };
  }, []);

  return (
    <div
      aria-hidden="true"
      style={{
        position: 'fixed',
        inset: 0,
        zIndex: 0,
        pointerEvents: 'none',
        overflow: 'hidden',
      }}
    >
      <canvas ref={canvasRef} style={{ display: 'block' }} />
      {/* Lighter radial vignette so white gaming shapes pop cleanly while text stays readable */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background:
            'radial-gradient(ellipse 64% 52% at 50% 34%, rgba(5,5,5,0.38) 0%, rgba(5,5,5,0.08) 65%, rgba(5,5,5,0.42) 100%)',
        }}
      />
    </div>
  );
}
