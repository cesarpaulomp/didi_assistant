import { describe, it, expect, vi, beforeEach } from 'vitest';
import { SettingsService } from './settings-service.js';
import { InMemorySettingsRepository } from '../database/settings-repository.js';
import { ValidationError } from './settings-types.js';

function createMocks(overrides: Record<string, unknown> = {}) {
  const repo = new InMemorySettingsRepository();
  const audio = {
    listInputDevices: vi.fn().mockResolvedValue([{ id: 'hw:1,0', name: 'Mic' }]),
    listOutputDevices: vi.fn().mockResolvedValue([{ id: 'hw:0,0', name: 'Out' }]),
    applyInputDevice: vi.fn().mockResolvedValue(undefined),
    applyOutputDevice: vi.fn().mockResolvedValue(undefined)
  };
  const wifi = { connect: vi.fn().mockResolvedValue(undefined) };
  const gemini = { setApiKey: vi.fn(), isConfigured: vi.fn().mockReturnValue(false) };
  const tts = { setVoice: vi.fn(), getVoice: vi.fn().mockReturnValue(null) };
  const deviceNameService = { setDeviceName: vi.fn().mockResolvedValue(undefined) };
  const deps: any = {
    repository: repo,
    audioDeviceService: audio,
    wifiService: wifi,
    geminiClient: gemini,
    ttsEngine: tts,
    deviceNameService,
    ...overrides
  };
  const service = new SettingsService(deps);
  return { service, repo, audio, wifi, gemini, tts, deviceNameService };
}

describe('SettingsService.getSettings', () => {
  it('retorna estado padrão', async () => {
    const { service } = createMocks();
    const payload = await service.getSettings();
    expect(payload.deviceName).toBe('Didi Assistant');
    expect(payload.wifi.ssid).toBeNull();
    expect(payload.wifi.hasPassword).toBe(false);
    expect(payload.gemini.isConfigured).toBe(false);
    expect(payload.language.selected).toBe('pt-BR');
    expect(payload.audioInput.availableDevices).toEqual([{ id: 'hw:1,0', name: 'Mic' }]);
  });

  it('reflete valores salvos', async () => {
    const { service, repo } = createMocks();
    repo.set('device_name', 'Didi Quarto');
    repo.set('wifi_ssid', 'SSID');
    repo.set('wifi_password', 'pass');
    repo.set('gemini_api_key', 'key');
    repo.set('language', 'en-US');
    repo.set('tts_voice', 'pt-BR-Wavenet-B');
    repo.set('audio_input_device', 'hw:1,0');
    repo.set('audio_output_device', 'hw:0,0');
    const payload = await service.getSettings();
    expect(payload.deviceName).toBe('Didi Quarto');
    expect(payload.wifi.ssid).toBe('SSID');
    expect(payload.wifi.hasPassword).toBe(true);
    expect(payload.gemini.isConfigured).toBe(true);
    expect(payload.language.selected).toBe('en-US');
    expect(payload.tts.selectedVoice).toBe('pt-BR-Wavenet-B');
    expect(payload.audioInput.selectedDevice).toBe('hw:1,0');
    expect(payload.audioOutput.selectedDevice).toBe('hw:0,0');
  });
});

describe('SettingsService.applySettings', () => {
  it('payload inválido', async () => {
    const { service } = createMocks();
    await expect(service.applySettings(null as any)).rejects.toBeInstanceOf(ValidationError);
  });

  it('valida idioma', async () => {
    const { service } = createMocks();
    await expect(service.applySettings({ language: 'xx-XX' })).rejects.toBeInstanceOf(ValidationError);
    await expect(service.applySettings({ language: '' })).rejects.toBeInstanceOf(ValidationError);
    await expect(service.applySettings({ language: 1 as any })).rejects.toBeInstanceOf(ValidationError);
  });

  it('valida voz', async () => {
    const { service } = createMocks();
    await expect(service.applySettings({ tts: { selectedVoice: 'nope' } })).rejects.toBeInstanceOf(ValidationError);
    await expect(service.applySettings({ tts: { selectedVoice: '' } })).rejects.toBeInstanceOf(ValidationError);
  });

  it('valida dispositivo entrada', async () => {
    const { service } = createMocks();
    await expect(service.applySettings({ audioInput: { selectedDevice: 'bad' } })).rejects.toBeInstanceOf(ValidationError);
    await expect(service.applySettings({ audioInput: { selectedDevice: '' } })).rejects.toBeInstanceOf(ValidationError);
    await expect(service.applySettings({ audioInput: { selectedDevice: 1 as any } })).rejects.toBeInstanceOf(ValidationError);
  });

  it('valida dispositivo saída', async () => {
    const { service } = createMocks();
    await expect(service.applySettings({ audioOutput: { selectedDevice: 'bad' } })).rejects.toBeInstanceOf(ValidationError);
  });

  it('valida ssid', async () => {
    const { service } = createMocks();
    await expect(service.applySettings({ wifi: { ssid: '' } })).rejects.toBeInstanceOf(ValidationError);
    await expect(service.applySettings({ wifi: { ssid: 1 as any } })).rejects.toBeInstanceOf(ValidationError);
  });

  it('valida deviceName', async () => {
    const { service } = createMocks();
    await expect(service.applySettings({ deviceName: '' })).resolves.toBeUndefined();
    await expect(service.applySettings({ deviceName: 1 as any })).rejects.toBeInstanceOf(ValidationError);
    await expect(service.applySettings({ deviceName: 'a'.repeat(27) })).rejects.toBeInstanceOf(ValidationError);
    await expect(service.applySettings({ deviceName: 'invalid!' })).rejects.toBeInstanceOf(ValidationError);
  });

  it('valida senha tipo', async () => {
    const { service } = createMocks();
    await expect(service.applySettings({ wifi: { password: 1 as any } })).rejects.toBeInstanceOf(ValidationError);
  });

  it('valida apiKey tipo', async () => {
    const { service } = createMocks();
    await expect(service.applySettings({ gemini: { apiKey: 1 as any } })).rejects.toBeInstanceOf(ValidationError);
  });

  it('persiste e aplica configurações completas', async () => {
    const { service, repo, wifi, audio, gemini, tts, deviceNameService } = createMocks();
    await service.applySettings({
      deviceName: 'Didi Sala',
      wifi: { ssid: 'SSID', password: 'pass' },
      gemini: { apiKey: 'key' },
      language: 'en-US',
      tts: { selectedVoice: 'pt-BR-Wavenet-A' },
      audioInput: { selectedDevice: 'hw:1,0' },
      audioOutput: { selectedDevice: 'hw:0,0' }
    });
    expect(repo.get('device_name')).toBe('Didi Sala');
    expect(repo.get('wifi_ssid')).toBe('SSID');
    expect(repo.get('wifi_password')).toBe('pass');
    expect(repo.get('gemini_api_key')).toBe('key');
    expect(repo.get('language')).toBe('en-US');
    expect(repo.get('tts_voice')).toBe('pt-BR-Wavenet-A');
    expect(repo.get('audio_input_device')).toBe('hw:1,0');
    expect(repo.get('audio_output_device')).toBe('hw:0,0');
    expect(wifi.connect).toHaveBeenCalledWith('SSID', 'pass');

    expect(audio.applyInputDevice).toHaveBeenCalledWith('hw:1,0');
    expect(audio.applyOutputDevice).toHaveBeenCalledWith('hw:0,0');
    expect(gemini.setApiKey).toHaveBeenCalledWith('key');
    expect(tts.setVoice).toHaveBeenCalledWith('pt-BR-Wavenet-A');
    expect(deviceNameService.setDeviceName).toHaveBeenCalledWith('Didi Sala');
  });

  it('preserva credenciais quando vazias/omitidas', async () => {
    const { service, repo, wifi } = createMocks();
    repo.set('wifi_ssid', 'OLD');
    repo.set('wifi_password', 'OLDPASS');
    repo.set('gemini_api_key', 'OLDKEY');
    await service.applySettings({
      wifi: { ssid: 'NEW' },
      gemini: {}
    });
    expect(repo.get('wifi_ssid')).toBe('NEW');
    expect(repo.get('wifi_password')).toBe('OLDPASS');
    expect(repo.get('gemini_api_key')).toBe('OLDKEY');
    // wifi connect uses stored password
    expect(wifi.connect).toHaveBeenCalledWith('NEW', 'OLDPASS');
  });

  it('não conecta wifi se senha ausente', async () => {
    const { service, repo, wifi } = createMocks();
    await service.applySettings({ wifi: { ssid: 'SSID' } });
    expect(wifi.connect).toHaveBeenCalledWith('SSID', '');
  });

  it('preserva deviceName quando vazio/omitido', async () => {
    const { service, repo, deviceNameService } = createMocks();
    repo.set('device_name', 'Didi Sala');
    await service.applySettings({ deviceName: '' });
    expect(repo.get('device_name')).toBe('Didi Sala');
    expect(deviceNameService.setDeviceName).not.toHaveBeenCalled();
  });

  it('sem deviceNameService não lança', async () => {
    const { service } = createMocks({ deviceNameService: undefined });
    await service.applySettings({ deviceName: 'Didi Sala' });
  });

  it('não aplica wifi se apenas password', async () => {
    const { service, wifi } = createMocks();
    await service.applySettings({ wifi: { password: 'pass' } });
    expect(wifi.connect).not.toHaveBeenCalled();
  });

  it('sem wifiService não lança', async () => {
    const { service } = createMocks({ wifiService: undefined });
    await service.applySettings({ wifi: { ssid: 'SSID', password: 'pass' } });
  });

  it('sem geminiClient/ttsEngine não lança', async () => {
    const { service } = createMocks({ geminiClient: undefined, ttsEngine: undefined });
    await service.applySettings({ gemini: { apiKey: 'key' }, tts: { selectedVoice: 'pt-BR-Wavenet-A' } });
  });

  it('não persiste nada se todos vazios', async () => {
    const { service, repo } = createMocks();
    await service.applySettings({});
    expect(repo.all()).toEqual({});
  });

  it('audio apply não lança se device presente', async () => {
    const { service, audio } = createMocks();
    await service.applySettings({ audioInput: { selectedDevice: 'hw:1,0' }, audioOutput: { selectedDevice: 'hw:0,0' } });
    expect(audio.applyInputDevice).toHaveBeenCalled();
    expect(audio.applyOutputDevice).toHaveBeenCalled();
  });

  it('usa supportedLanguages/voices injetados', async () => {
    const langs = [{ code: 'fr-FR', name: 'Français' }];
    const voices = [{ id: 'fr-voice', name: 'Voix' }];
    const { service } = createMocks({ supportedLanguages: langs, supportedVoices: voices });
    const payload = await service.getSettings();
    expect(payload.language.available).toBe(langs);
    expect(payload.tts.availableVoices).toBe(voices);
    expect(payload.language.selected).toBe('fr-FR');
    expect(payload.tts.selectedVoice).toBe('fr-voice');
  });

  it('fallback quando listas vazias', async () => {
    const { service } = createMocks({ supportedLanguages: [], supportedVoices: [] });
    const payload = await service.getSettings();
    expect(payload.language.selected).toBe('pt-BR');
    expect(payload.tts.selectedVoice).toBe('');
  });
});
