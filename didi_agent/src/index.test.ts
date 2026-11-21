import { describe, it, expect, vi } from 'vitest';
import { unlinkSync } from 'node:fs';
import { createApp, main } from './index.js';

describe('index', () => {
  it('createApp sem dbPath usa in-memory', () => {
    const app = createApp();
    expect(app.settingsService).toBeDefined();
    expect(app.bleController).toBeDefined();
  });

  it('createApp com dbPath', () => {
    const tmp = `${process.cwd()}/idx-${Date.now()}.db`;
    const app = createApp(tmp);
    expect(app.settingsService).toBeDefined();
    try { unlinkSync(tmp); } catch { /* ignore */ }
  });

  it('main executa', async () => {
    const spy = vi.spyOn(console, 'log').mockImplementation(() => {});
    await main();
    expect(spy).toHaveBeenCalled();
    spy.mockRestore();
  });
});
