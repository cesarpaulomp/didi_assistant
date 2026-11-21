import { describe, it, expect, vi } from 'vitest';
import {
  parseAlsaDevices,
  AlsaAudioDeviceService,
  ExecFileCommandRunner
} from './audio-device-service.js';
import type { CommandRunner } from './audio-device-service.js';

describe('parseAlsaDevices', () => {
  it('parseia saída do arecord', () => {
    const output = `**** List of CAPTURE Hardware Devices ****
card 1: Device [USB PnP Sound Device], device 0: USB Audio [USB Audio]
  Subdevices: 1/1
  Subdevice #0: subdevice #0
`;
    const devices = parseAlsaDevices(output);
    expect(devices).toEqual([{ id: 'hw:1,0', name: 'USB PnP Sound Device' }]);
  });

  it('deduplica ids', () => {
    const output = `card 1: Dev [Name], device 0: Audio [Audio]
card 1: Dev [Name], device 0: Audio [Audio]
`;
    expect(parseAlsaDevices(output).length).toBe(1);
  });

  it('retorna vazio para saída inválida', () => {
    expect(parseAlsaDevices('')).toEqual([]);
  });
});

describe('AlsaAudioDeviceService', () => {
  it('listInputDevices usa runner', async () => {
    const runner: CommandRunner = {
      run: vi.fn().mockResolvedValue({ stdout: 'card 1: Dev [Mic], device 0: Audio [Audio]\n', stderr: '' })
    };
    const svc = new AlsaAudioDeviceService(runner);
    const devices = await svc.listInputDevices();
    expect(devices).toEqual([{ id: 'hw:1,0', name: 'Mic' }]);
    expect(runner.run).toHaveBeenCalledWith('arecord', ['-l']);
  });

  it('listOutputDevices usa aplay', async () => {
    const runner: CommandRunner = {
      run: vi.fn().mockResolvedValue({ stdout: '', stderr: '' })
    };
    const svc = new AlsaAudioDeviceService(runner);
    await svc.listOutputDevices();
    expect(runner.run).toHaveBeenCalledWith('aplay', ['-l']);
  });

  it('retorna [] em erro', async () => {
    const runner: CommandRunner = {
      run: vi.fn().mockRejectedValue(new Error('fail'))
    };
    const svc = new AlsaAudioDeviceService(runner);
    expect(await svc.listInputDevices()).toEqual([]);
    expect(await svc.listOutputDevices()).toEqual([]);
  });

  it('apply não lança', async () => {
    const svc = new AlsaAudioDeviceService({ run: vi.fn() });
    await svc.applyInputDevice('hw:0,0');
    await svc.applyOutputDevice('hw:0,0');
  });
});

describe('ExecFileCommandRunner', () => {
  it('instancia', () => {
    const r = new ExecFileCommandRunner();
    expect(typeof r.run).toBe('function');
  });

  it('executa comando', async () => {
    const r = new ExecFileCommandRunner();
    const res = await r.run(process.execPath, ['--version']);
    expect(res.stdout).toContain('v');
  });

  it('executa comando inexistente lança', async () => {
    const r = new ExecFileCommandRunner();
    await expect(r.run('definitely-not-a-command-xyz', [])).rejects.toThrow();
  });
});
