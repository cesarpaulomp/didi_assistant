import { execFile } from 'node:child_process';
import { promisify } from 'node:util';

export interface AudioDevice {
  id: string;
  name: string;
}

export interface IAudioDeviceService {
  listInputDevices(): Promise<AudioDevice[]>;
  listOutputDevices(): Promise<AudioDevice[]>;
  applyInputDevice(deviceId: string): Promise<void>;
  applyOutputDevice(deviceId: string): Promise<void>;
}

export interface CommandRunner {
  run(command: string, args: string[]): Promise<{ stdout: string; stderr: string }>;
}

export class ExecFileCommandRunner implements CommandRunner {
  async run(command: string, args: string[]): Promise<{ stdout: string; stderr: string }> {
    const exec = promisify(execFile);
    const { stdout, stderr } = await exec(command, args);
    return { stdout: stdout ?? '', stderr: stderr ?? '' };
  }
}

export function parseAlsaDevices(output: string): AudioDevice[] {
  const devices: AudioDevice[] = [];
  const lines = output.split(/\r?\n/);
  for (const line of lines) {
    const match = line.match(/^card\s+(\d+):\s*[^[]*\[([^\]]*)\].*device\s+(\d+):/);
    if (match) {
      const cardNum = match[1];
      const name = match[2].trim();
      const devNum = match[3];
      devices.push({ id: `hw:${cardNum},${devNum}`, name });
    }
  }
  const seen = new Set<string>();
  return devices.filter((d) => {
    if (seen.has(d.id)) return false;
    seen.add(d.id);
    return true;
  });
}

export class AlsaAudioDeviceService implements IAudioDeviceService {
  constructor(private readonly runner: CommandRunner = new ExecFileCommandRunner()) {}

  async listInputDevices(): Promise<AudioDevice[]> {
    try {
      const { stdout } = await this.runner.run('arecord', ['-l']);
      return parseAlsaDevices(stdout);
    } catch {
      return [];
    }
  }

  async listOutputDevices(): Promise<AudioDevice[]> {
    try {
      const { stdout } = await this.runner.run('aplay', ['-l']);
      return parseAlsaDevices(stdout);
    } catch {
      return [];
    }
  }

  async applyInputDevice(_deviceId: string): Promise<void> {
    return;
  }

  async applyOutputDevice(_deviceId: string): Promise<void> {
    return;
  }
}
