export interface IWifiService {
  connect(ssid: string, password: string): Promise<void>;
}

export interface CommandRunner {
  run(command: string, args: string[]): Promise<{ stdout: string; stderr: string }>;
}

export class NmcliWifiService implements IWifiService {
  constructor(private readonly runner: CommandRunner) {}

  async connect(ssid: string, password: string): Promise<void> {
    await this.runner.run('nmcli', ['dev', 'wifi', 'connect', ssid, 'password', password]);
  }
}
