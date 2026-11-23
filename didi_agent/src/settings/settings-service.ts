import {
  ISettingsRepository
} from '../database/settings-repository.js';
import type { IAudioDeviceService } from '../audio/audio-device-service.js';
import type { IWifiService } from '../network/wifi-service.js';
import type { IGeminiClient } from '../ai/gemini-client.js';
import type { ITtsEngine } from '../tts/tts-engine.js';
import {
  isSupportedLanguage,
  isSupportedVoice,
  SUPPORTED_LANGUAGES,
  SUPPORTED_VOICES
} from '../config/supported-options.js';
import type {
  LanguageOption,
  SettingsPayload,
  SettingsWritePayload,
  VoiceOption
} from './settings-types.js';
import { ValidationError as ValidationErrorClass } from './settings-types.js';

export interface IDeviceNameService {
  setDeviceName(name: string): Promise<void>;
}

export const DEFAULT_DEVICE_NAME = 'Didi Assistant';

export interface SettingsServiceDeps {
  repository: ISettingsRepository;
  audioDeviceService: IAudioDeviceService;
  wifiService?: IWifiService;
  geminiClient?: IGeminiClient;
  ttsEngine?: ITtsEngine;
  deviceNameService?: IDeviceNameService;
  supportedLanguages?: LanguageOption[];
  supportedVoices?: VoiceOption[];
}

export class SettingsService {
  private readonly repository: ISettingsRepository;
  private readonly audioDeviceService: IAudioDeviceService;
  private readonly wifiService?: IWifiService;
  private readonly geminiClient?: IGeminiClient;
  private readonly ttsEngine?: ITtsEngine;
  private readonly deviceNameService?: IDeviceNameService;
  private readonly supportedLanguages: LanguageOption[];
  private readonly supportedVoices: VoiceOption[];

  constructor(deps: SettingsServiceDeps) {
    this.repository = deps.repository;
    this.audioDeviceService = deps.audioDeviceService;
    this.wifiService = deps.wifiService;
    this.geminiClient = deps.geminiClient;
    this.ttsEngine = deps.ttsEngine;
    this.deviceNameService = deps.deviceNameService;
    this.supportedLanguages = deps.supportedLanguages ?? SUPPORTED_LANGUAGES;
    this.supportedVoices = deps.supportedVoices ?? SUPPORTED_VOICES;
  }

  async getSettings(): Promise<SettingsPayload> {
    const deviceName = this.repository.get('device_name') ?? DEFAULT_DEVICE_NAME;
    const ssid = this.repository.get('wifi_ssid');
    const hasPassword = this.repository.has('wifi_password') && (this.repository.get('wifi_password') ?? '') !== '';
    const isConfigured =
      this.repository.has('gemini_api_key') && (this.repository.get('gemini_api_key') ?? '') !== '';

    const selectedLanguage = this.repository.get('language') ?? this.supportedLanguages[0]?.code ?? 'pt-BR';
    const selectedVoice = this.repository.get('tts_voice') ?? this.supportedVoices[0]?.id ?? '';
    const selectedInput = this.repository.get('audio_input_device');
    const selectedOutput = this.repository.get('audio_output_device');

    const inputDevices = await this.audioDeviceService.listInputDevices();
    const outputDevices = await this.audioDeviceService.listOutputDevices();

    return {
      deviceName,
      wifi: { ssid, hasPassword },
      gemini: { isConfigured },
      language: { selected: selectedLanguage, available: this.supportedLanguages },
      tts: { selectedVoice, availableVoices: this.supportedVoices },
      audioInput: { selectedDevice: selectedInput, availableDevices: inputDevices },
      audioOutput: { selectedDevice: selectedOutput, availableDevices: outputDevices }
    };
  }

  async applySettings(payload: SettingsWritePayload): Promise<void> {
    if (!payload || typeof payload !== 'object') {
      throw new ValidationErrorClass('Payload inválido');
    }

    // Validation
    if (payload.deviceName !== undefined && payload.deviceName !== '') {
      if (typeof payload.deviceName !== 'string') {
        throw new ValidationErrorClass('Nome do dispositivo inválido');
      }
      const trimmed = payload.deviceName.trim();
      if (trimmed.length < 1 || trimmed.length > 26) {
        throw new ValidationErrorClass('Nome do dispositivo inválido');
      }
      if (!/^[A-Za-z0-9 _-]+$/.test(trimmed)) {
        throw new ValidationErrorClass('Nome do dispositivo inválido');
      }
    }

    if (payload.language !== undefined) {
      if (typeof payload.language !== 'string' || payload.language.trim() === '' || !isSupportedLanguage(payload.language)) {
        throw new ValidationErrorClass('Idioma não suportado');
      }
    }

    if (payload.tts?.selectedVoice !== undefined) {
      const voice = payload.tts.selectedVoice;
      if (typeof voice !== 'string' || voice.trim() === '' || !isSupportedVoice(voice)) {
        throw new ValidationErrorClass('Voz não suportada');
      }
    }

    if (payload.audioInput?.selectedDevice !== undefined) {
      const device = payload.audioInput.selectedDevice;
      if (typeof device !== 'string' || device.trim() === '') {
        throw new ValidationErrorClass('Dispositivo de entrada inválido');
      }
      const inputs = await this.audioDeviceService.listInputDevices();
      if (!inputs.some((d) => d.id === device)) {
        throw new ValidationErrorClass('Dispositivo de entrada inválido');
      }
    }

    if (payload.audioOutput?.selectedDevice !== undefined) {
      const device = payload.audioOutput.selectedDevice;
      if (typeof device !== 'string' || device.trim() === '') {
        throw new ValidationErrorClass('Dispositivo de saída inválido');
      }
      const outputs = await this.audioDeviceService.listOutputDevices();
      if (!outputs.some((d) => d.id === device)) {
        throw new ValidationErrorClass('Dispositivo de saída inválido');
      }
    }

    if (payload.wifi?.ssid !== undefined) {
      const ssid = payload.wifi.ssid;
      if (typeof ssid !== 'string' || ssid.trim() === '') {
        throw new ValidationErrorClass('SSID inválido');
      }
    }

    if (payload.wifi?.password !== undefined && payload.wifi.password !== '' && typeof payload.wifi.password !== 'string') {
      throw new ValidationErrorClass('Senha inválida');
    }

    if (payload.gemini?.apiKey !== undefined && payload.gemini.apiKey !== '' && typeof payload.gemini.apiKey !== 'string') {
      throw new ValidationErrorClass('Chave de API inválida');
    }

    // Persist
    const entries: Record<string, string> = {};
    if (payload.deviceName) {
      entries.device_name = payload.deviceName.trim();
    }
    if (payload.wifi?.ssid) {
      entries.wifi_ssid = payload.wifi.ssid;
    }
    if (payload.wifi?.password) {
      entries.wifi_password = payload.wifi.password;
    }
    if (payload.gemini?.apiKey) {
      entries.gemini_api_key = payload.gemini.apiKey;
    }
    if (payload.language) {
      entries.language = payload.language;
    }
    if (payload.tts?.selectedVoice) {
      entries.tts_voice = payload.tts.selectedVoice;
    }
    if (payload.audioInput?.selectedDevice) {
      entries.audio_input_device = payload.audioInput.selectedDevice;
    }
    if (payload.audioOutput?.selectedDevice) {
      entries.audio_output_device = payload.audioOutput.selectedDevice;
    }

    if (Object.keys(entries).length > 0) {
      this.repository.setMany(entries);
    }

    // Apply runtime
    if (payload.deviceName && this.deviceNameService) {
      await this.deviceNameService.setDeviceName(payload.deviceName.trim());
    }

    if (payload.wifi?.ssid && this.wifiService) {
      const password =
        payload.wifi.password && payload.wifi.password !== ''
          ? payload.wifi.password
          : (this.repository.get('wifi_password') ?? '');
      await this.wifiService.connect(payload.wifi.ssid, password);
    }

    if (payload.audioInput?.selectedDevice) {
      await this.audioDeviceService.applyInputDevice(payload.audioInput.selectedDevice);
    }
    if (payload.audioOutput?.selectedDevice) {
      await this.audioDeviceService.applyOutputDevice(payload.audioOutput.selectedDevice);
    }
    if (payload.tts?.selectedVoice && this.ttsEngine) {
      this.ttsEngine.setVoice(payload.tts.selectedVoice);
    }
    if (payload.gemini?.apiKey && this.geminiClient) {
      this.geminiClient.setApiKey(payload.gemini.apiKey);
    }
  }
}
