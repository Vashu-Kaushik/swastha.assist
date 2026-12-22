'use client';

import React, { useEffect, useRef, useState } from 'react';
import { cn } from '@/lib/utils';

function prefersReducedMotion(): boolean {
  if (typeof window === 'undefined') return true;
  return (
    document.documentElement.classList.contains('reduced-motion') ||
    window.matchMedia('(prefers-reduced-motion: reduce)').matches
  );
}

/**
 * Thin forest-to-terracotta reading progress hairline pinned beneath the sticky nav.
 */
export function ScrollProgressBar() {
  const barRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    let rafId = 0;
    const update = () => {
      if (!barRef.current) return;
      const scrollTop = window.scrollY;
      const docHeight = document.documentElement.scrollHeight - window.innerHeight;
      const progress = docHeight > 0 ? Math.min(1, Math.max(0, scrollTop / docHeight)) : 0;
      barRef.current.style.transform = `scaleX(${progress})`;
    };

    const onScroll = () => {
      cancelAnimationFrame(rafId);
      rafId = requestAnimationFrame(update);
    };

    update();
    window.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('resize', onScroll, { passive: true });
    return () => {
      cancelAnimationFrame(rafId);
      window.removeEventListener('scroll', onScroll);
      window.removeEventListener('resize', onScroll);
    };
  }, []);

  return (
    <div
      aria-hidden="true"
      className="pointer-events-none fixed left-0 right-0 top-16 z-50 h-[2px] bg-transparent"
    >
      <div
        ref={barRef}
        className="h-full w-full origin-left scale-x-0 bg-gradient-to-r from-forest via-sage to-terracotta will-change-transform"
      />
    </div>
  );
}

interface RevealOnScrollProps {
  children: React.ReactNode;
  className?: string;
  delay?: number;
  variant?: 'up' | 'left' | 'right' | 'scale' | 'fade';
  as?: 'div' | 'section' | 'article' | 'header' | 'p' | 'h2' | 'h3';
}

/**
 * Smooth GPU-composited scroll reveal triggered once as an element enters the viewport.
 */
export function RevealOnScroll({
  children,
  className,
  delay = 0,
  variant = 'up',
  as = 'div',
}: RevealOnScrollProps) {
  const ref = useRef<HTMLElement | null>(null);
  const [visible, setVisible] = useState(false);

  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    if (prefersReducedMotion() || typeof IntersectionObserver === 'undefined') {
      setVisible(true);
      return;
    }

    const observer = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting) {
          setVisible(true);
          observer.unobserve(el);
        }
      },
      { threshold: 0.12, rootMargin: '0px 0px -40px 0px' }
    );

    observer.observe(el);
    return () => observer.disconnect();
  }, []);

  const Tag = as as React.ElementType;

  return (
    <Tag
      ref={ref}
      style={{ transitionDelay: `${delay}ms` }}
      className={cn(
        'motion-reveal',
        `motion-reveal-${variant}`,
        visible && 'is-visible',
        className
      )}
    >
      {children}
    </Tag>
  );
}

interface ParallaxTiltFrameProps {
  src: string;
  alt: string;
  imgClassName?: string;
  className?: string;
  /** Gentle slow Ken Burns breath for the hero lifestyle photo */
  breathing?: boolean;
  /** Subtle vertical parallax as the page scrolls (best for hero) */
  scrollParallax?: boolean;
  /** Mount curtain/zoom-settle animation for above-the-fold hero photo */
  priorityReveal?: boolean;
  /** Maximum tilt degrees on cursor glide */
  maxTilt?: number;
}

/**
 * Editorial photograph frame with cursor-glide 3D tilt, inverse inner image parallax,
 * warm sunlit sheen following the pointer, optional scroll parallax, and gentle breathing zoom.
 */
export function ParallaxTiltFrame({
  src,
  alt,
  imgClassName,
  className,
  breathing = false,
  scrollParallax = false,
  priorityReveal = false,
  maxTilt = 4,
}: ParallaxTiltFrameProps) {
  const frameRef = useRef<HTMLDivElement | null>(null);
  const imgRef = useRef<HTMLImageElement | null>(null);
  const sheenRef = useRef<HTMLDivElement | null>(null);
  const scrollWrapRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    if (!scrollParallax || prefersReducedMotion()) return;
    let rafId = 0;
    const onScroll = () => {
      cancelAnimationFrame(rafId);
      rafId = requestAnimationFrame(() => {
        if (!scrollWrapRef.current) return;
        const y = Math.min(48, Math.max(-20, window.scrollY * 0.08));
        scrollWrapRef.current.style.transform = `translate3d(0, ${y}px, 0)`;
      });
    };
    window.addEventListener('scroll', onScroll, { passive: true });
    return () => {
      cancelAnimationFrame(rafId);
      window.removeEventListener('scroll', onScroll);
    };
  }, [scrollParallax]);

  const handleMove = (e: React.MouseEvent<HTMLDivElement>) => {
    if (prefersReducedMotion()) return;
    const el = frameRef.current;
    if (!el) return;
    const rect = el.getBoundingClientRect();
    const px = (e.clientX - rect.left) / rect.width; // 0..1
    const py = (e.clientY - rect.top) / rect.height; // 0..1
    const dx = px - 0.5; // -0.5..0.5
    const dy = py - 0.5;

    const rotY = dx * maxTilt * 2;
    const rotX = -dy * maxTilt * 2;

    el.style.transition = 'transform 120ms ease-out, box-shadow 250ms ease-out';
    el.style.transform = `perspective(1000px) rotateX(${rotX.toFixed(2)}deg) rotateY(${rotY.toFixed(2)}deg) translate3d(0, -3px, 0)`;

    if (imgRef.current) {
      imgRef.current.style.transition = 'transform 140ms ease-out';
      imgRef.current.style.transform = `scale(1.06) translate3d(${(-dx * 12).toFixed(1)}px, ${(-dy * 12).toFixed(1)}px, 0)`;
    }

    if (sheenRef.current) {
      sheenRef.current.style.opacity = '1';
      sheenRef.current.style.background = `radial-gradient(420px circle at ${(px * 100).toFixed(1)}% ${(py * 100).toFixed(1)}%, rgba(255, 250, 236, 0.28), rgba(255, 250, 236, 0.06) 38%, transparent 70%)`;
    }
  };

  const handleLeave = () => {
    const el = frameRef.current;
    if (el) {
      el.style.transition = 'transform 520ms cubic-bezier(0.22, 1, 0.36, 1), box-shadow 420ms ease-out';
      el.style.transform = 'perspective(1000px) rotateX(0deg) rotateY(0deg) translate3d(0, 0, 0)';
    }
    if (imgRef.current) {
      imgRef.current.style.transition = 'transform 600ms cubic-bezier(0.22, 1, 0.36, 1)';
      imgRef.current.style.transform = '';
    }
    if (sheenRef.current) {
      sheenRef.current.style.opacity = '0';
    }
  };

  return (
    <div ref={scrollWrapRef} className={cn('will-change-transform', className)}>
      <div
        ref={frameRef}
        onMouseMove={handleMove}
        onMouseLeave={handleLeave}
        className={cn(
          'tilt-photo-frame group relative overflow-hidden rounded-lg border border-line bg-white',
          priorityReveal && 'hero-photo-reveal'
        )}
      >
        <img
          ref={imgRef}
          src={src}
          alt={alt}
          className={cn(
            'w-full object-cover will-change-transform',
            breathing && 'hero-ken-burns',
            imgClassName
          )}
        />
        {/* Warm sunlit cursor-glide sheen */}
        <div
          ref={sheenRef}
          aria-hidden="true"
          className="pointer-events-none absolute inset-0 opacity-0 transition-opacity duration-300"
        />
      </div>
    </div>
  );
}

interface SpotlightCardProps {
  children: React.ReactNode;
  className?: string;
  /** Slight 3D tilt on cursor glide */
  tilt?: boolean;
}

/**
 * Editorial card with a whisper-subtle cursor-following sage/ivory spotlight glow and lift.
 */
export function SpotlightCard({ children, className, tilt = false }: SpotlightCardProps) {
  const cardRef = useRef<HTMLDivElement | null>(null);
  const glowRef = useRef<HTMLDivElement | null>(null);

  const handleMove = (e: React.MouseEvent<HTMLDivElement>) => {
    if (prefersReducedMotion()) return;
    const el = cardRef.current;
    if (!el) return;
    const rect = el.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;

    if (glowRef.current) {
      glowRef.current.style.opacity = '1';
      glowRef.current.style.background = `radial-gradient(360px circle at ${x.toFixed(0)}px ${y.toFixed(0)}px, rgba(120, 150, 129, 0.14), rgba(183, 121, 76, 0.05) 45%, transparent 72%)`;
    }

    if (tilt) {
      const dx = x / rect.width - 0.5;
      const dy = y / rect.height - 0.5;
      el.style.transition = 'transform 140ms ease-out, border-color 220ms ease, box-shadow 220ms ease';
      el.style.transform = `perspective(900px) rotateX(${(-dy * 3).toFixed(2)}deg) rotateY(${(dx * 3).toFixed(2)}deg) translate3d(0, -3px, 0)`;
    }
  };

  const handleLeave = () => {
    if (glowRef.current) {
      glowRef.current.style.opacity = '0';
    }
    if (tilt && cardRef.current) {
      cardRef.current.style.transition = 'transform 500ms cubic-bezier(0.22, 1, 0.36, 1), border-color 250ms ease, box-shadow 300ms ease';
      cardRef.current.style.transform = 'perspective(900px) rotateX(0deg) rotateY(0deg) translate3d(0, 0, 0)';
    }
  };

  return (
    <div
      ref={cardRef}
      onMouseMove={handleMove}
      onMouseLeave={handleLeave}
      className={cn(
        'spotlight-card relative overflow-hidden transition-all duration-300 hover:-translate-y-0.5 hover:border-forest/30 hover:shadow-[0_12px_28px_-14px_rgba(24,61,50,0.2)]',
        className
      )}
    >
      <div
        ref={glowRef}
        aria-hidden="true"
        className="pointer-events-none absolute inset-0 opacity-0 transition-opacity duration-300"
      />
      <div className="relative z-10 h-full">{children}</div>
    </div>
  );
}
