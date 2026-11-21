import { describe, it, expect } from 'vitest';
import {
  SUPPORTED_LANGUAGES,
  SUPPORTED_VOICES,
  isSupportedLanguage,
  isSupportedVoice
} from './supported-options.js';

describe('supported-options', () => {
  it('lista idiomas e vozes', () => {
    expect(SUPPORTED_LANGUAGES.length).toBeGreaterThan(0);
    expect(SUPPORTED_VOICES.length).toBeGreaterThan(0);
  });

  it('isSupportedLanguage', () => {
    expect(isSupportedLanguage('pt-BR')).toBe(true);
    expect(isSupportedLanguage('xx-XX')).toBe(false);
  });

  it('isSupportedVoice', () => {
    expect(isSupportedVoice(SUPPORTED_VOICES[0].id)).toBe(true);
    expect(isSupportedVoice('nope')).toBe(false);
  });
});
