import React from 'react';
import Link from 'next/link';
import { ArrowLeft } from 'lucide-react';
import { PublicNav } from '@/components/PublicNav';
import { PublicFooter } from '@/components/PublicFooter';

const LEGAL_CONTENT: Record<string, { title: string; updated: string; paragraphs: string[] }> = {
  privacy: {
    title: 'Privacy Policy',
    updated: 'December 2026 (Draft for Demonstration Release)',
    paragraphs: [
      'Swastha Assist treats personal health records, mental wellness logs, reflections, and uploaded medical documents as sensitive personal information. Only data needed to power your chosen wellness tools is collected.',
      'Private health records are never stored in browser localStorage and are never shared automatically with family members, community users, or platform administrators.',
      'You may export your complete account data in JSON format or permanently delete your account and stored documents from Settings at any time.',
      'Prior to collecting real patient data in production, a formal legal review aligned with India’s Digital Personal Data Protection (DPDP) framework is required.',
    ],
  },
  terms: {
    title: 'Terms of Use',
    updated: 'December 2026 (Draft for Demonstration Release)',
    paragraphs: [
      'Swastha Assist is provided for personal preventive wellness organization and educational reference. By using the platform, you agree not to upload unlawful content, impersonate healthcare professionals, or share medical misinformation in community discussions.',
      'Users under 18 require guardian consent confirmation before recording sensitive health metrics. Demonstration accounts contain synthetic sample records only.',
    ],
  },
  'medical-disclaimer': {
    title: 'Medical Disclaimer',
    updated: 'December 2026',
    paragraphs: [
      'Swastha Assist does NOT provide medical diagnoses, prescribe medication, modify dosages, or replace qualified doctors, dietitians, physiotherapists, or mental health professionals.',
      'Traditional Indian wellness practices (including Ayurveda-inspired kitchen routines, yoga, pranayama, mudras, and Satvik/Rajsik/Tamsik concepts) are offered solely as cultural and complementary lifestyle education — never as proven cures for disease.',
      'In a medical or mental health emergency in India, contact Emergency Services at 112, Tele-MANAS at 14416 (1-800-891-4416), or KIRAN at 1800-599-0019 immediately.',
    ],
  },
  accessibility: {
    title: 'Accessibility Statement',
    updated: 'December 2026',
    paragraphs: [
      'Swastha Assist targets WCAG 2.2 AA accessibility across desktop and mobile devices: semantic HTML landmarks, visible keyboard focus indicators, sufficient color contrast, descriptive image alt text, reduced-motion support, and accessible form labels.',
      'A one-click Larger Text (Senior-Friendly) mode is available in the navigation bar and Settings, alongside English and Hindi (Noto Sans Devanagari) language support.',
    ],
  },
  contact: {
    title: 'Contact & Support',
    updated: 'December 2026',
    paragraphs: [
      'Swastha Assist evolved from a university project into a full-stack preventive wellness architecture. External email delivery (SMTP) is unconfigured in local development mode.',
      'For urgent physical or mental health concerns, please contact a licensed clinician or dial India’s emergency line (112) or Tele-MANAS (14416).',
    ],
  },
};

export default async function LegalPage({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const page = LEGAL_CONTENT[slug] || LEGAL_CONTENT['privacy'];

  return (
    <div className="min-h-screen bg-ivory">
      <PublicNav />
      <main className="mx-auto max-w-3xl px-5 py-16 lg:px-10">
        <Link href="/" className="inline-flex items-center gap-1.5 text-sm text-forest hover:underline">
          <ArrowLeft className="h-4 w-4" /> Back to Home
        </Link>
        <h1 className="mt-6 font-serif text-4xl font-semibold text-ink">{page.title}</h1>
        <p className="mt-2 text-xs text-ink-secondary">Last updated: {page.updated}</p>
        <div className="mt-8 space-y-5 border-t border-line pt-8 text-base leading-relaxed text-ink-secondary">
          {page.paragraphs.map((p, idx) => (
            <p key={idx}>{p}</p>
          ))}
        </div>
      </main>
      <PublicFooter />
    </div>
  );
}
