'use client';

import React from 'react';

interface MacroRingProps {
  loggedKcal: number;
  targetKcal: number | null;
  proteinG: number;
  targetProteinG: number | null;
  carbsG: number;
  targetCarbsG: number | null;
  fatG: number;
  targetFatG: number | null;
  fiberG: number;
  targetFiberG: number | null;
  eligibleForTarget: boolean;
}

function MacroBar({
  label,
  value,
  target,
  colorClass,
}: {
  label: string;
  value: number;
  target: number | null;
  colorClass: string;
}) {
  const pct = target && target > 0 ? Math.min(100, Math.round((value / target) * 100)) : 0;
  return (
    <div className="space-y-1.5">
      <div className="flex items-baseline justify-between text-xs">
        <span className="font-semibold text-ink">{label}</span>
        <span className="text-ink-secondary font-medium">
          <strong className="text-ink">{value}g</strong>
          {target ? ` / ${target}g` : ''}
        </span>
      </div>
      <div className="h-2 w-full overflow-hidden rounded-full bg-ivory-muted">
        <div
          className={`h-full rounded-full transition-all duration-500 ${colorClass}`}
          style={{ width: `${target ? pct : value > 0 ? 45 : 0}%` }}
        />
      </div>
    </div>
  );
}

export function MacroRing({
  loggedKcal,
  targetKcal,
  proteinG,
  targetProteinG,
  carbsG,
  targetCarbsG,
  fatG,
  targetFatG,
  fiberG,
  targetFiberG,
  eligibleForTarget,
}: MacroRingProps) {
  const radius = 58;
  const circumference = 2 * Math.PI * radius;
  const ratio =
    eligibleForTarget && targetKcal && targetKcal > 0
      ? Math.min(1, loggedKcal / targetKcal)
      : loggedKcal > 0
      ? 0.35
      : 0;
  const dashOffset = circumference * (1 - ratio);
  const remaining =
    eligibleForTarget && targetKcal ? Math.max(0, Math.round(targetKcal - loggedKcal)) : null;

  return (
    <div className="surface-card p-6">
      <div className="grid grid-cols-1 items-center gap-8 md:grid-cols-12">
        {/* SVG Circular Progress Ring (MyFitnessPal / HealthifyMe inspired) */}
        <div className="flex items-center justify-center gap-6 md:col-span-5">
          <div className="relative h-36 w-36 shrink-0">
            <svg viewBox="0 0 140 140" className="h-full w-full -rotate-90" aria-hidden="true">
              <circle cx="70" cy="70" r={radius} fill="none" stroke="#E8EDE6" strokeWidth="12" />
              <circle
                cx="70"
                cy="70"
                r={radius}
                fill="none"
                stroke="#183D32"
                strokeWidth="12"
                strokeLinecap="round"
                strokeDasharray={circumference}
                strokeDashoffset={dashOffset}
                className="transition-all duration-500"
              />
            </svg>
            <div className="absolute inset-0 flex flex-col items-center justify-center text-center">
              <span className="font-serif text-2xl font-semibold leading-none text-ink">
                {Math.round(loggedKcal)}
              </span>
              <span className="mt-1 text-[11px] font-semibold uppercase tracking-wider text-ink-secondary">
                kcal logged
              </span>
            </div>
          </div>

          <div className="space-y-2 text-xs">
            <div>
              <p className="text-ink-secondary">Reference Estimate</p>
              <p className="font-serif text-lg font-semibold text-ink">
                {eligibleForTarget && targetKcal ? `${targetKcal} kcal` : 'Not shown (<18)'}
              </p>
            </div>
            {remaining !== null && (
              <div>
                <p className="text-ink-secondary">Remaining (approx.)</p>
                <p className="font-serif text-lg font-semibold text-forest">{remaining} kcal</p>
              </div>
            )}
            <p className="max-w-[170px] text-[10px] leading-snug text-ink-secondary">
              Non-prescriptive maintenance estimate. No deficit targets for minors.
            </p>
          </div>
        </div>

        {/* Horizontal Macro Progress Bars */}
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 md:col-span-7">
          <MacroBar label="Protein" value={proteinG} target={targetProteinG} colorClass="bg-forest" />
          <MacroBar label="Carbohydrates" value={carbsG} target={targetCarbsG} colorClass="bg-sage" />
          <MacroBar label="Healthy Fats" value={fatG} target={targetFatG} colorClass="bg-terracotta" />
          <MacroBar label="Dietary Fiber" value={fiberG} target={targetFiberG} colorClass="bg-[#4E6E82]" />
        </div>
      </div>
    </div>
  );
}
