import { describe, it, expect } from 'vitest';
import { TtsEngine } from './tts-engine.js';

describe('TtsEngine', () => {
  it('inicia sem voz', () => {
    const t = new TtsEngine();
    expect(t.getVoice()).toBeNull();
  });

  it('setVoice define voz', () => {
    const t = new TtsEngine();
    t.setVoice('v1');
    expect(t.getVoice()).toBe('v1');
  });
});
