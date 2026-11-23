import { DIDI_SERVICE_UUID, SETTINGS_CHARACTERISTIC_UUID } from './ble-constants.js';
import type { BleSettingsController } from './ble-settings-controller.js';
import type { BlenoModule } from './bleno-types.js';

export class BlenoBleServer {
  private readonly controller: BleSettingsController;
  private name: string;
  private readonly bleno: BlenoModule;
  private updateValueCallback: ((data: Buffer) => void) | null = null;
  private characteristic: unknown = null;
  private started = false;

  constructor(controller: BleSettingsController, name: string, bleno: BlenoModule) {
    this.controller = controller;
    this.name = name;
    this.bleno = bleno;
  }

  async start(): Promise<void> {
    if (this.started) return;
    this.started = true;
    this.bleno.on('stateChange', (state: unknown) => {
      if (state === 'poweredOn') {
        this.setupServices();
      }
    });
    // If already powered on
    if (this.bleno.state === 'poweredOn') {
      this.setupServices();
    }
  }

  private setupServices(): void {
    const self = this;
    const characteristic = new this.bleno.Characteristic({
      uuid: SETTINGS_CHARACTERISTIC_UUID,
      properties: ['read', 'write', 'notify'],
      onReadRequest(offset: number, callback: (result: number, data?: Buffer) => void) {
        self.controller.handleRead().then((json) => {
          callback(self.bleno.RESULT_SUCCESS, Buffer.from(json));
        }).catch(() => {
          callback(1);
        });
      },
      onWriteRequest(data: Buffer, offset: number, withoutResponse: boolean, callback: (result: number) => void) {
        self.controller.handleWrite(data.toString()).then(() => {
          callback(self.bleno.RESULT_SUCCESS);
        }).catch(() => {
          callback(1);
        });
      },
      onSubscribe(maxValueSize: number, updateValueCallback: (data: Buffer) => void) {
        self.updateValueCallback = updateValueCallback;
      },
      onUnsubscribe() {
        self.updateValueCallback = null;
      }
    });
    this.characteristic = characteristic;
    const service = new this.bleno.PrimaryService({
      uuid: DIDI_SERVICE_UUID,
      characteristics: [characteristic]
    });
    this.bleno.setServices([service], (error?: Error) => {
      if (error) {
        // eslint-disable-next-line no-console
        console.error('Failed to set services:', error);
        return;
      }
      this.bleno.startAdvertising(this.name, [DIDI_SERVICE_UUID], (advError?: Error) => {
        if (advError) {
          // eslint-disable-next-line no-console
          console.error('Failed to start advertising:', advError);
        }
      });
    });
  }

  async stop(): Promise<void> {
    this.started = false;
    this.bleno.stopAdvertising();
  }

  async setDeviceName(name: string): Promise<void> {
    this.name = name;
    if (this.started) {
      this.bleno.stopAdvertising(() => {
        this.bleno.startAdvertising(name, [DIDI_SERVICE_UUID]);
      });
    }
  }

  notify(data: string): void {
    if (this.updateValueCallback) {
      this.updateValueCallback(Buffer.from(data));
    }
  }
}
