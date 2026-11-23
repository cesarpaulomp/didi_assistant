export type SettingKey =
  | 'wifi_ssid'
  | 'wifi_password'
  | 'gemini_api_key'
  | 'tts_voice'
  | 'language'
  | 'audio_input_device'
  | 'audio_output_device';

export interface LanguageOption {
  code: string;
  name: string;
}

export interface VoiceOption {
  id: string;
  name: string;
}

export interface AudioDevice {
  id: string;
  name: string;
}

export interface WifiReadSettings {
  ssid: string | null;
  hasPassword: boolean;
}

export interface GeminiReadSettings {
  isConfigured: boolean;
}

export interface LanguageReadSettings {
  selected: string;
  available: LanguageOption[];
}

export interface TtsReadSettings {
  selectedVoice: string;
  availableVoices: VoiceOption[];
}

export interface AudioReadSettings {
  selectedDevice: string | null;
  availableDevices: AudioDevice[];
}

export interface SettingsPayload {
  deviceName: string;
  wifi: WifiReadSettings;
  gemini: GeminiReadSettings;
  language: LanguageReadSettings;
  tts: TtsReadSettings;
  audioInput: AudioReadSettings;
  audioOutput: AudioReadSettings;
}

export interface WifiWriteInput {
  ssid?: string;
  password?: string;
}

export interface GeminiWriteInput {
  apiKey?: string;
}

export interface SettingsWritePayload {
  deviceName?: string;
  wifi?: WifiWriteInput;
  gemini?: GeminiWriteInput;
  language?: string;
  tts?: { selectedVoice?: string };
  audioInput?: { selectedDevice?: string };
  audioOutput?: { selectedDevice?: string };
}

export class ValidationError extends Error {
  constructor(message: string) {
    super(message);
    this.name = 'ValidationError';
  }
}
