import { describe, it, expect } from 'vitest';
import { ValidationError } from './settings-types.js';

describe('ValidationError', () => {
  it('deve criar erro com nome e mensagem', () => {
    const err = new ValidationError('msg');
    expect(err.message).toBe('msg');
    expect(err.name).toBe('ValidationError');
    expect(err instanceof Error).toBe(true);
  });
});
