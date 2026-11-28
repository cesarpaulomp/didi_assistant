import { InMemorySettingsRepository, SqliteSettingsRepository } from './database/settings-repository.js';
import { AlsaAudioDeviceService } from './audio/audio-device-service.js';
import { NmcliWifiService } from './network/wifi-service.js';
import { GeminiClient } from './ai/gemini-client.js';
import { TtsEngine } from './tts/tts-engine.js';
import { SettingsService } from './settings/settings-service.js';
import { BleSettingsController } from './bluetooth/ble-settings-controller.js';
import { createBleServer } from './bluetooth/ble-factory.js';

export interface AppContext {
  settingsService: SettingsService;
  bleController: BleSettingsController;
  bleServer: unknown;
}

export function createApp(dbPath?: string): AppContext {
  const repository = dbPath ? new SqliteSettingsRepository(dbPath) : new InMemorySettingsRepository();
  const audioDeviceService = new AlsaAudioDeviceService();
  const wifiService = new NmcliWifiService({
    run: async (command: string, args: string[]) => {
      const { execFile } = await import('node:child_process');
      const { promisify } = await import('node:util');
      const exec = promisify(execFile);
      const { stdout, stderr } = await exec(command, args);
      return { stdout: stdout ?? '', stderr: stderr ?? '' };
    }
  });
  const geminiClient = new GeminiClient();
  const ttsEngine = new TtsEngine();
  const settingsService = new SettingsService({
    repository,
    audioDeviceService,
    wifiService,
    geminiClient,
    ttsEngine
  });
  let bleServer: unknown = null;
  const notifier = { notify: (data: string) => (bleServer as { notify?: (d: string) => void } | null)?.notify?.(data) };
  const bleControllerWithNotifier = new BleSettingsController(settingsService, notifier);
  bleServer = createBleServer(bleControllerWithNotifier, 'Didi Assistant');
  // Replace controller reference? Keep original controller for context
  const bleController = bleControllerWithNotifier;
  return { settingsService, bleController, bleServer };
}

export async function main(): Promise<void> {
  const dbPath = process.env.DIDI_DB_PATH ?? './didi.db';
  const app = createApp(dbPath);
  const server = app.bleServer as { start?: () => Promise<void> } | null;
  if (server?.start) {
    try {
      await server.start();
      console.log('BLE advertising started (Didi Assistant)');
    } catch (err) {
      console.error('Failed to start BLE advertising:', err);
    }
  } else {
    console.warn('BLE server unavailable: @abandonware/bleno not loaded. Advertising DISABLED.');
  }
  console.log('Didi agent started');
  void app;
}

const isMain = import.meta.url === `file://${process.argv[1]}`;
if (isMain) {
  main().catch((err) => {
    console.error(err);
    process.exit(1);
  });
}
