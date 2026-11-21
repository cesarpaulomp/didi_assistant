import { describe, it, expect } from 'vitest';
import { GeminiClient } from './gemini-client.js';

describe('GeminiClient', () => {
  it('inicia não configurado', () => {
    const c = new GeminiClient();
    expect(c.isConfigured()).toBe(false);
    expect(c.getApiKey()).toBeNull();
  });

  it('setApiKey configura', () => {
    const c = new GeminiClient();
    c.setApiKey('key123');
    expect(c.isConfigured()).toBe(true);
    expect(c.getApiKey()).toBe('key123');
  });

  it('chave vazia não configura', () => {
    const c = new GeminiClient();
    c.setApiKey('');
    expect(c.isConfigured()).toBe(false);
  });
});
