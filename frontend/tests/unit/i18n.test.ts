import { describe, expect, it } from 'vitest';
import { languageFromPreference, messages, translate } from '../../src/i18n';

describe('English and Hindi product messages', () => {
  it('provides a translation for every supported user message', () => {
    expect(Object.keys(messages.hi).sort()).toEqual(Object.keys(messages.en).sort());
    expect(translate('hi', 'headline')).toContain('बेहतर');
    expect(languageFromPreference('hi')).toBe('hi');
    expect(languageFromPreference(null)).toBe('en');
  });
});
