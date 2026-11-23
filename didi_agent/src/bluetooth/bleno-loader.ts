import type { BlenoModule } from './bleno-types.js';

export function loadBleno(): BlenoModule | null {
  try {
    // eslint-disable-next-line @typescript-eslint/no-var-requires
    const mod = require('@abandonware/bleno') as BlenoModule;
    return mod;
  } catch {
    return null;
  }
}

export type { BlenoModule };
