export interface BlenoCharacteristic {
  uuid: string;
  properties: string[];
  onReadRequest?: (offset: number, callback: (result: number, data?: Buffer) => void) => void;
  onWriteRequest?: (data: Buffer, offset: number, withoutResponse: boolean, callback: (result: number) => void) => void;
  onSubscribe?: (maxValueSize: number, updateValueCallback: (data: Buffer) => void) => void;
  onUnsubscribe?: () => void;
}

export interface BlenoPrimaryService {
  uuid: string;
  characteristics: BlenoCharacteristic[];
}

export interface BlenoModule {
  state: string;
  on(event: string, listener: (...args: unknown[]) => void): void;
  removeListener(event: string, listener: (...args: unknown[]) => void): void;
  setServices(services: unknown[], callback: (error?: Error) => void): void;
  startAdvertising(name: string, serviceUuids: string[], callback?: (error?: Error) => void): void;
  stopAdvertising(callback?: (error?: Error) => void): void;
  Characteristic: new (options: Partial<BlenoCharacteristic>) => BlenoCharacteristic;
  PrimaryService: new (options: { uuid: string; characteristics: BlenoCharacteristic[] }) => BlenoPrimaryService;
  RESULT_SUCCESS: number;
}
