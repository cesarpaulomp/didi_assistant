import { describe, it, expect, vi } from 'vitest';
import { SettingsService } from '../settings/settings-service.js';
import { InMemorySettingsRepository } from '../database/settings-repository.js';
import { BleSettingsController } from './ble-settings-controller.js';

function createService() {
  const repo = new InMemorySettingsRepository();
  const audio = {
    listInputDevices: vi.fn().mockResolvedValue([{ id: 'hw:1,0', name: 'Mic' }]),
    listOutputDevices: vi.fn().mockResolvedValue([{ id: 'hw:0,0', name: 'Out' }]),
    applyInputDevice: vi.fn().mockResolvedValue(undefined),
    applyOutputDevice: vi.fn().mockResolvedValue(undefined)
  };
  return new SettingsService({ repository: repo, audioDeviceService: audio as any });
}

describe('BleSettingsController', () => {
  it('handleRead retorna JSON', async () => {
    const svc = createService();
    const controller = new BleSettingsController(svc);
    const raw = await controller.handleRead();
    const parsed = JSON.parse(raw);
    expect(parsed.wifi.hasPassword).toBe(false);
  });

  it('handleWrite sucesso notifica', async () => {
    const svc = createService();
    const notifier = { notify: vi.fn() };
    const controller = new BleSettingsController(svc, notifier);
    const result = await controller.handleWrite(JSON.stringify({ language: 'en-US' }));
    expect(result.status).toBe('success');
    expect(notifier.notify).toHaveBeenCalled();
  });

  it('handleWrite erro notifica', async () => {
    const svc = createService();
    const notifier = { notify: vi.fn() };
    const controller = new BleSettingsController(svc, notifier);
    const result = await controller.handleWrite('{invalid json');
    expect(result.status).toBe('error');
    expect(result.message).toBeDefined();
    expect(notifier.notify).toHaveBeenCalled();
  });

  it('handleWrite sem notifier', async () => {
    const svc = createService();
    const controller = new BleSettingsController(svc);
    const result = await controller.handleWrite(JSON.stringify({ language: 'pt-BR' }));
    expect(result.status).toBe('success');
  });
});
