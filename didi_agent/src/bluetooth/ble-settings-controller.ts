import type { SettingsService } from '../settings/settings-service.js';
import type { SettingsWritePayload } from '../settings/settings-types.js';

export interface BleWriteResult {
  status: 'success' | 'error';
  message?: string;
}

export interface BleNotifier {
  notify(data: string): void;
}

export class BleSettingsController {
  private readonly settingsService: SettingsService;
  private readonly notifier?: BleNotifier;

  constructor(settingsService: SettingsService, notifier?: BleNotifier) {
    this.settingsService = settingsService;
    this.notifier = notifier;
  }

  async handleRead(): Promise<string> {
    const payload = await this.settingsService.getSettings();
    return JSON.stringify(payload);
  }

  async handleWrite(raw: string): Promise<BleWriteResult> {
    try {
      const payload = JSON.parse(raw) as SettingsWritePayload;
      await this.settingsService.applySettings(payload);
      const result: BleWriteResult = { status: 'success' };
      this.notifier?.notify(JSON.stringify(result));
      return result;
    } catch (error) {
      const message = error instanceof Error ? error.message : 'Erro desconhecido';
      const result: BleWriteResult = { status: 'error', message };
      this.notifier?.notify(JSON.stringify(result));
      return result;
    }
  }
}
