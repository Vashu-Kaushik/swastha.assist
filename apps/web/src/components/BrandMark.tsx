import React from 'react';
import { cn } from '@/lib/utils';

interface BrandMarkProps {
  variant?: 'light' | 'dark';
  showTagline?: boolean;
  className?: string;
}

/**
 * Refined Swastha Assist emblem adapted from the founder's original four-arm, four-dot mark:
 * - Preserves the 4 flowing symmetrical curved arms and 4 quadrant bindus
 *   (Diet / Nutrition, Mental Wellness, Physical Fitness, Routine)
 * - Harmonized padding inside a rounded square frame with editorial brand colors
 * - Light & dark variants for navbar, dashboard sidebar, auth pages, and footer
 */
export function BrandLogo({ variant = 'dark', showTagline = false, className }: BrandMarkProps) {
  const isLight = variant === 'light';
  const strokeColor = isLight ? '#F7F5EF' : '#183D32';
  const bgFill = isLight ? 'rgba(247, 245, 239, 0.1)' : '#FFFFFF';
  const borderColor = isLight ? 'rgba(247, 245, 239, 0.28)' : '#DCE2DA';

  // Four pillar bindu colors harmonized from original logo (red->terracotta, blue->slate, brown->ochre, gray->sage)
  const dotTopLeft = isLight ? '#DFA378' : '#B7794C';     // Diet / Nutrition
  const dotTopRight = isLight ? '#9CB4C4' : '#4E6E82';    // Mental Wellness
  const dotBottomLeft = isLight ? '#C9A26B' : '#9B6B38';  // Physical Fitness
  const dotBottomRight = isLight ? '#9FB5A4' : '#6A8372'; // Routine

  return (
    <span className={cn('inline-flex items-center gap-2.5 select-none', className)}>
      <svg
        width="36"
        height="36"
        viewBox="0 0 40 40"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        aria-hidden="true"
        className="shrink-0"
      >
        <rect
          x="1.5"
          y="1.5"
          width="37"
          height="37"
          rx="9"
          fill={bgFill}
          stroke={borderColor}
          strokeWidth="1.2"
        />
        {/* Four graceful curved arms adapted from the original Swastha Assist mark */}
        <path
          d="M20 20 V12.5 C20 10.1 21.8 9 24.4 9 H27.2 C28.8 9 30 8.5 31 7.6"
          stroke={strokeColor}
          strokeWidth="2.3"
          strokeLinecap="round"
        />
        <path
          d="M20 20 H27.5 C29.9 20 31 21.8 31 24.4 V27.2 C31 28.8 31.5 30 32.4 31"
          stroke={strokeColor}
          strokeWidth="2.3"
          strokeLinecap="round"
        />
        <path
          d="M20 20 V27.5 C20 29.9 18.2 31 15.6 31 H12.8 C11.2 31 10 31.5 9 32.4"
          stroke={strokeColor}
          strokeWidth="2.3"
          strokeLinecap="round"
        />
        <path
          d="M20 20 H12.5 C10.1 20 9 18.2 9 15.6 V12.8 C9 11.2 8.5 10 7.6 9"
          stroke={strokeColor}
          strokeWidth="2.3"
          strokeLinecap="round"
        />
        {/* Four pillar bindus */}
        <circle cx="14.2" cy="14.2" r="2.3" fill={dotTopLeft} />
        <circle cx="25.8" cy="14.2" r="2.3" fill={dotTopRight} />
        <circle cx="14.2" cy="25.8" r="2.3" fill={dotBottomLeft} />
        <circle cx="25.8" cy="25.8" r="2.3" fill={dotBottomRight} />
      </svg>
      <span className="flex flex-col leading-none">
        <span
          className={cn(
            'whitespace-nowrap font-serif text-lg font-semibold tracking-tight',
            isLight ? 'text-ivory' : 'text-ink'
          )}
        >
          Swastha Assist
        </span>
        {showTagline && (
          <span
            className={cn(
              'mt-0.5 text-[11px] tracking-wide',
              isLight ? 'text-ivory/75' : 'text-ink-secondary'
            )}
          >
            Ancient wisdom. Modern wellness.
          </span>
        )}
      </span>
    </span>
  );
}
