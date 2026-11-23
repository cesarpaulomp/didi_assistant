import { describe, it, expect, vi, beforeEach } from 'vitest';
import { BlenoBleServer } from './bleno-server.js';
import type { BlenoModule } from './bleno-types.js';
import { BleSettingsController } from './ble-settings-controller.js';
import { SettingsService } from '../settings/settings-service.js';
import { InMemorySettingsRepository } from '../database/settings-repository.js';

function createController() {
  const repo = new InMemorySettingsRepository();
  const audio = {
    listInputDevices: vi.fn().mockResolvedValue([]),
    listOutputDevices: vi.fn().mockResolvedValue([]),
    applyInputDevice: vi.fn().mockResolvedValue(undefined),
    applyOutputDevice: vi.fn().mockResolvedValue(undefined)
  };
  const svc = new SettingsService({ repository: repo, audioDeviceService: audio as any });
  return new BleSettingsController(svc);
}

function createMockBleno(): BlenoModule & { triggerState: (s: string) => void } {
  let stateListener: ((s: unknown) => void) | null = null;
  const mock: any = {
    state: 'poweredOn',
    RESULT_SUCCESS: 0,
    on: vi.fn((event: string, cb: (...a: unknown[]) => void) => {
      if (event === 'stateChange') stateListener = cb as (s: unknown) => void;
    }),
    removeListener: vi.fn(),
    setServices: vi.fn((_s: unknown, cb: (e?: Error) => void) => cb()),
    startAdvertising: vi.fn((_n: string, _u: string[], cb?: (e?: Error) => void) => cb && cb()),
    stopAdvertising: vi.fn((cb?: (e?: Error) => void) => cb && cb()),
    Characteristic: class {
      constructor(opts: Record<string, unknown>) {
        Object.assign(this, opts);
      }
    },
    PrimaryService: class {
      constructor(opts: { uuid: string; characteristics: unknown[] }) {
        Object.assign(this, opts);
      }
    },
    triggerState: (s: string) => stateListener?.(s)
  };
  return mock;
}

describe('BlenoBleServer', () => {
  it('start sets up services and advertising', async () => {
    const controller = createController();
    const bleno = createMockBleno();
    const server = new BlenoBleServer(controller, 'Didi', bleno);
    await server.start();
    // trigger state change
    bleno.triggerState('poweredOn');
    expect(bleno.setServices).toHaveBeenCalled();
    expect(bleno.startAdvertising).toHaveBeenCalledWith('Didi', ['0000D1D1-0000-1000-8000-00805F9B34FB'], expect.any(Function));
  });

  it('stop calls stopAdvertising', async () => {
    const controller = createController();
    const bleno = createMockBleno();
    const server = new BlenoBleServer(controller, 'Didi', bleno);
    await server.stop();
    expect(bleno.stopAdvertising).toHaveBeenCalled();
  });

  it('setDeviceName updates advertising', async () => {
    const controller = createController();
    const bleno = createMockBleno();
    const server = new BlenoBleServer(controller, 'Didi', bleno);
    (server as any).started = true;
    await server.setDeviceName('Didi Sala');
    expect(bleno.stopAdvertising).toHaveBeenCalled();
  });

  it('notify calls updateValueCallback', async () => {
    const controller = createController();
    const bleno = createMockBleno();
    const server = new BlenoBleServer(controller, 'Didi', bleno);
    const cb = vi.fn();
    (server as any).updateValueCallback = cb;
    server.notify('{"status":"success"}');
    expect(cb).toHaveBeenCalled();
  });
});
