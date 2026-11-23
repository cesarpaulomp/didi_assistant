import { describe, it, expect, vi } from 'vitest';
import { BleServer } from './ble-server.js';
import type { IBlePeripheral } from './ble-server.js';

describe('BleServer', () => {
  it('start/stop/register', async () => {
    const peripheral: IBlePeripheral = {
      startAdvertising: vi.fn().mockResolvedValue(undefined),
      stopAdvertising: vi.fn().mockResolvedValue(undefined),
      setServices: vi.fn().mockResolvedValue(undefined)
    };
    const server = new BleServer(peripheral, 'Test');
    await server.start();
    await server.registerServices([{ id: 1 }]);
    await server.stop();
    expect(peripheral.startAdvertising).toHaveBeenCalled();
    expect(peripheral.setServices).toHaveBeenCalled();
    expect(peripheral.stopAdvertising).toHaveBeenCalled();
  });

  it('setDeviceName atualiza anúncio', async () => {
    const peripheral: IBlePeripheral = {
      startAdvertising: vi.fn().mockResolvedValue(undefined),
      stopAdvertising: vi.fn().mockResolvedValue(undefined),
      setServices: vi.fn().mockResolvedValue(undefined)
    };
    const server = new BleServer(peripheral, 'Test');
    await server.setDeviceName('Didi Quarto');
    expect(peripheral.startAdvertising).toHaveBeenCalledWith('Didi Quarto', [expect.any(String)]);
  });
});
