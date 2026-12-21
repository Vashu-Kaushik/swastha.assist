'use client';

import React, { useEffect, useState } from 'react';
import { API_BASE } from '@/lib/api';
import { cn } from '@/lib/utils';

interface UserAvatarProps {
  name: string;
  avatarUrl?: string | null;
  size?: 'sm' | 'md' | 'lg' | 'xl';
  shape?: 'circle' | 'rounded';
  className?: string;
}

const SIZE_CLASSES = {
  sm: 'h-7 w-7 text-[11px]',
  md: 'h-10 w-10 text-sm',
  lg: 'h-20 w-20 text-2xl',
  xl: 'h-28 w-28 text-3xl',
};

function getInitials(name: string): string {
  const parts = name.replace(/\(.*?\)/g, '').trim().split(/\s+/).filter(Boolean);
  if (parts.length === 0) return 'S';
  if (parts.length === 1) return parts[0].slice(0, 2).toUpperCase();
  return (parts[0][0] + parts[parts.length - 1][0]).toUpperCase();
}

export function UserAvatar({
  name,
  avatarUrl,
  size = 'md',
  shape = 'circle',
  className,
}: UserAvatarProps) {
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    setFailed(false);
  }, [avatarUrl]);

  const fullSrc = avatarUrl
    ? avatarUrl.startsWith('http')
      ? avatarUrl
      : `${API_BASE}${avatarUrl}`
    : null;

  const shapeCls = shape === 'circle' ? 'rounded-full' : 'rounded-lg';

  if (fullSrc && !failed) {
    return (
      <img
        src={fullSrc}
        alt={`${name} profile photo`}
        onError={() => setFailed(true)}
        className={cn(
          'shrink-0 border border-line bg-white object-cover',
          SIZE_CLASSES[size],
          shapeCls,
          className
        )}
      />
    );
  }

  return (
    <span
      aria-label={`${name} initials`}
      className={cn(
        'inline-flex shrink-0 items-center justify-center border border-forest/20 bg-forest-light font-serif font-medium text-forest select-none',
        SIZE_CLASSES[size],
        shapeCls,
        className
      )}
    >
      {getInitials(name)}
    </span>
  );
}
