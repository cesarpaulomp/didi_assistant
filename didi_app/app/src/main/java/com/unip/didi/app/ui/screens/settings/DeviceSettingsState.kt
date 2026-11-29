package com.unip.didi.app.ui.screens.settings

import com.unip.didi.app.wifi.WifiNetwork

data class DeviceSettingsState(
    val agentVersion: String = "1.0",
    val versionIncompatible: Boolean = false,
    val hardwareTruncated: Boolean = false,
    val loadId: Int = 0,
    val wifiNetworks: List<WifiNetwork> = emptyList(),
    val wifiScanError: String? = null,
    val isLoading: Boolean = false,
    val isSaving: Boolean = false,
    val deviceName: String = "",
    val wifiSsid: String = "",
    val wifiPassword: String = "",
    val wifiHasPassword: Boolean = false,
    val geminiApiKey: String = "",
    val geminiIsConfigured: Boolean = false,
    val selectedLanguage: String = "pt-BR",
    val availableLanguages: List<LanguageOptionDto> = emptyList(),
    val selectedVoice: String = "",
    val availableVoices: List<VoiceOptionDto> = emptyList(),
    val selectedAudioInput: String? = null,
    val availableAudioInputs: List<AudioDeviceDto> = emptyList(),
    val selectedAudioOutput: String? = null,
    val availableAudioOutputs: List<AudioDeviceDto> = emptyList(),
    val errorMessage: String? = null,
    val saveError: String? = null,
    val saveSuccess: Boolean = false,
    val nameChangedOnSave: Boolean = false
)
