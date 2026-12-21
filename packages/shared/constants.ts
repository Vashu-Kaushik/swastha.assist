export const WELLNESS_PILLARS = [
  'routine',
  'nutrition',
  'fitness',
  'mental_wellness',
] as const;

export type WellnessPillar = (typeof WELLNESS_PILLARS)[number];

export const USER_ROLES = [
  'user',
  'caregiver',
  'professional',
  'content_editor',
  'moderator',
  'admin',
] as const;

export type UserRole = (typeof USER_ROLES)[number];

export const INDIA_CRISIS_HELPLINES = [
  {
    name: 'Emergency Services (India)',
    number: '112',
    hours: '24×7 Toll-free',
    description: 'Immediate medical, ambulance, or safety emergency.',
  },
  {
    name: 'Tele-MANAS (Govt. of India)',
    number: '14416',
    altNumber: '1-800-891-4416',
    hours: '24×7 Free & Confidential',
    description: 'National mental health support helpline by MoHFW.',
  },
  {
    name: 'KIRAN Mental Health Helpline',
    number: '1800-599-0019',
    hours: '24×7 Toll-free',
    description: 'Support across 13 languages for distress and counseling.',
  },
] as const;
