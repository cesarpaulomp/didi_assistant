import { describe, it, expect, vi } from 'vitest';
import { NmcliWifiService } from './wifi-service.js';
import type { CommandRunner } from './wifi-service.js';

describe('NmcliWifiService', () => {
  it('chama nmcli com ssid e senha', async () => {
    const runner: CommandRunner = { run: vi.fn().mockResolvedValue({ stdout: '', stderr: '' }) };
    const svc = new NmcliWifiService(runner);
    await svc.connect('MySSID', 'secret');
    expect(runner.run).toHaveBeenCalledWith('nmcli', ['dev', 'wifi', 'connect', 'MySSID', 'password', 'secret']);
  });

  it('propaga erro', async () => {
    const runner: CommandRunner = { run: vi.fn().mockRejectedValue(new Error('fail')) };
    const svc = new NmcliWifiService(runner);
    await expect(svc.connect('a', 'b')).rejects.toThrow('fail');
  });
});
