import { DIDI_SERVICE_UUID } from './ble-constants.js';

export interface IBlePeripheral {
  startAdvertising(name: string, serviceUuids: string[]): Promise<void>;
  stopAdvertising(): Promise<void>;
  setServices(services: unknown[]): Promise<void>;
}

export class BleServer {
  private readonly peripheral: IBlePeripheral;
  private readonly name: string;

  constructor(peripheral: IBlePeripheral, name = 'Didi') {
    this.peripheral = peripheral;
    this.name = name;
  }

  async start(): Promise<void> {
    await this.peripheral.startAdvertising(this.name, [DIDI_SERVICE_UUID]);
  }

  async stop(): Promise<void> {
    await this.peripheral.stopAdvertising();
  }

  async registerServices(services: unknown[]): Promise<void> {
    await this.peripheral.setServices(services);
  }
}
