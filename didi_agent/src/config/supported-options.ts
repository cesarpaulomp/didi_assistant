import type { LanguageOption, VoiceOption } from '../settings/settings-types.js';

export const SUPPORTED_LANGUAGES: LanguageOption[] = [
  { code: 'pt-BR', name: 'Português (Brasil)' },
  { code: 'en-US', name: 'English (US)' },
  { code: 'es-ES', name: 'Español' }
];

export const SUPPORTED_VOICES: VoiceOption[] = [
  { id: 'pt-BR-Wavenet-A', name: 'Voz Feminina Padrão' },
  { id: 'pt-BR-Wavenet-B', name: 'Voz Masculina Padrão' },
  { id: 'pt-BR-Neural2-A', name: 'Neural Natural Feminina' }
];

export function isSupportedLanguage(code: string): boolean {
  return SUPPORTED_LANGUAGES.some((l) => l.code === code);
}

export function isSupportedVoice(id: string): boolean {
  return SUPPORTED_VOICES.some((v) => v.id === id);
}
