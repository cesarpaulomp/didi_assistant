import type { BlenoModule } from './bleno-types.js';

import { createRequire } from 'node:module';

export function loadBleno(): BlenoModule | null {
  try {
    const require = createRequire(import.meta.url);
    const mod = require('@abandonware/bleno') as BlenoModule;
    return mod;
  } catch {
    return null;
  }
}

export type { BlenoModule };
