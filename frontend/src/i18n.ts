export const messages = {
  en: {
    planner: 'Plot planner', farmSetup: 'Farm setup', howItWorks: 'How it works', dataEvidence: 'Data & evidence',
    headline: 'Make room for a better season.', manage: 'Manage farms and plots', reset: 'Reset plan', evaluate: 'Evaluate current plot',
    evaluating: 'Evaluating…', demo: 'DEMO DATA', wordsTitle: 'See the whole picture.', language: 'हिन्दी', queued: 'Offline edits are saved in this browser session and will sync when connected.',
  },
  hi: {
    planner: 'खेत की योजना', farmSetup: 'खेत की जानकारी', howItWorks: 'यह कैसे काम करता है', dataEvidence: 'डेटा और प्रमाण',
    headline: 'बेहतर मौसम के लिए जगह बनाएं।', manage: 'खेत और प्लॉट प्रबंधित करें', reset: 'योजना रीसेट करें', evaluate: 'वर्तमान प्लॉट का मूल्यांकन',
    evaluating: 'मूल्यांकन जारी…', demo: 'डेमो डेटा', wordsTitle: 'पूरी तस्वीर देखें।', language: 'English', queued: 'ऑफ़लाइन बदलाव इस ब्राउज़र सत्र में सुरक्षित हैं और कनेक्शन मिलने पर सिंक होंगे।',
  },
} as const;

export type Locale = keyof typeof messages;
export type MessageKey = keyof typeof messages.en;
export function translate(locale: Locale, key: MessageKey): string { return messages[locale][key]; }

export function languageFromPreference(value: string | null): Locale { return value === 'hi' ? 'hi' : 'en'; }
