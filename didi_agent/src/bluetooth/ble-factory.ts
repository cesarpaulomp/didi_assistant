import { BleSettingsController } from './ble-settings-controller.js';
import { BlenoBleServer } from './bleno-server.js';
import { loadBleno } from './bleno-loader.js';
import type { SettingsService } from '../settings/settings-service.js';

export function createBleServer(controller: BleSettingsController, deviceName: string): BlenoBleServer | null {
  const bleno = loadBleno();
  if (!bleno) return null;
  return new BlenoBleServer(controller, deviceName, bleno);
}
