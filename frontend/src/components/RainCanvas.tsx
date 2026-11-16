import React, { useEffect, useRef } from 'react';

interface RainCanvasProps {
  enabled: boolean;
  rainIntensity?: 'light' | 'moderate' | 'heavy'; // Can be tuned from live weather feed
}

interface Drop {
  x: number;
  y: number;
  length: number;
  speed: number;
  opacity: number;
  thickness: number;
}

interface Splash {
  x: number;
  y: number;
  radius: number;
  maxRadius: number;
  opacity: number;
}

export const RainCanvas: React.FC<RainCanvasProps> = ({
  enabled,
  rainIntensity = 'moderate',
}) => {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);

  useEffect(() => {
    if (!enabled) return;

    const canvas = canvasRef.current;
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    let animId: number;
    let width = (canvas.width = window.innerWidth);
    let height = (canvas.height = window.innerHeight);

    const handleResize = () => {
      if (!canvas) return;
      width = canvas.width = window.innerWidth;
      height = canvas.height = window.innerHeight;
    };
    window.addEventListener('resize', handleResize);

    // Particle parameters based on weather intensity
    const dropCount = rainIntensity === 'heavy' ? 240 : rainIntensity === 'moderate' ? 160 : 90;
    const baseSpeed = rainIntensity === 'heavy' ? 24 : rainIntensity === 'moderate' ? 18 : 12;

    // Angle: ~70° diagonal wind slant (South-West Monsoon typical vector)
    const slantX = Math.cos((70 * Math.PI) / 180);
    const slantY = Math.sin((70 * Math.PI) / 180);

    const drops: Drop[] = [];
    for (let i = 0; i < dropCount; i++) {
      drops.push({
        x: Math.random() * (width + 300) - 150,
        y: Math.random() * height,
        length: Math.random() * 20 + 15,
        speed: baseSpeed + Math.random() * 8,
        opacity: Math.random() * 0.45 + 0.25,
        thickness: Math.random() * 1.2 + 0.8,
      });
    }

    const splashes: Splash[] = [];

    // Radar Doppler sweep pulse
    let radarPulseRadius = 0;
    const radarMaxRadius = Math.max(width, height) * 0.85;

    const render = () => {
      ctx.clearRect(0, 0, width, height);

      // 1. Subtle TV Weather Radar Doppler Pulse
      radarPulseRadius += 2.5;
      if (radarPulseRadius > radarMaxRadius) {
        radarPulseRadius = 0;
      }
      const radarCenterX = width * 0.45;
      const radarCenterY = height * 0.55;

      const pulseGrad = ctx.createRadialGradient(
        radarCenterX,
        radarCenterY,
        Math.max(0, radarPulseRadius - 40),
        radarCenterX,
        radarCenterY,
        radarPulseRadius
      );
      pulseGrad.addColorStop(0, 'rgba(6, 182, 212, 0)');
      pulseGrad.addColorStop(0.7, 'rgba(6, 182, 212, 0.04)');
      pulseGrad.addColorStop(1, 'rgba(56, 189, 248, 0.08)');

      ctx.fillStyle = pulseGrad;
      ctx.beginPath();
      ctx.arc(radarCenterX, radarCenterY, radarPulseRadius, 0, Math.PI * 2);
      ctx.fill();

      // 2. Render Falling Rain Streaks
      ctx.lineCap = 'round';
      for (let i = 0; i < drops.length; i++) {
        const d = drops[i];

        ctx.strokeStyle = `rgba(186, 230, 253, ${d.opacity})`;
        ctx.lineWidth = d.thickness;

        ctx.beginPath();
        ctx.moveTo(d.x, d.y);
        ctx.lineTo(d.x + d.length * slantX, d.y + d.length * slantY);
        ctx.stroke();

        d.x += d.speed * slantX;
        d.y += d.speed * slantY;

        // Ground splash trigger
        if (d.y > height - Math.random() * 100) {
          if (Math.random() < 0.25 && splashes.length < 40) {
            splashes.push({
              x: d.x,
              y: d.y,
              radius: 1,
              maxRadius: Math.random() * 9 + 4,
              opacity: 0.6,
            });
          }
          // Wrap around top
          d.y = -20;
          d.x = Math.random() * (width + 300) - 150;
        }

        if (d.x > width + 100) {
          d.x = -50;
        }
      }

      // 3. Ground Splash Ripples
      for (let j = splashes.length - 1; j >= 0; j--) {
        const s = splashes[j];
        ctx.strokeStyle = `rgba(186, 230, 253, ${s.opacity})`;
        ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.ellipse(s.x, s.y, s.radius * 1.8, s.radius * 0.7, 0, 0, Math.PI * 2);
        ctx.stroke();

        s.radius += 0.55;
        s.opacity -= 0.035;

        if (s.opacity <= 0 || s.radius >= s.maxRadius) {
          splashes.splice(j, 1);
        }
      }

      animId = requestAnimationFrame(render);
    };

    animId = requestAnimationFrame(render);

    return () => {
      cancelAnimationFrame(animId);
      window.removeEventListener('resize', handleResize);
    };
  }, [enabled, rainIntensity]);

  if (!enabled) return null;

  return (
    <canvas
      ref={canvasRef}
      className="absolute inset-0 pointer-events-none z-10 w-full h-full"
    />
  );
};
