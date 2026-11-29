package com.unip.didi.app.ui.screens.settings

data class LanguageOptionDto(val code: String, val name: String)
data class VoiceOptionDto(val id: String, val name: String)
data class AudioDeviceDto(val id: String, val name: String)

data class SettingsPayload(
    val deviceName: String,
    val wifiSsid: String?,
    val wifiHasPassword: Boolean,
    val geminiIsConfigured: Boolean,
    val selectedLanguage: String,
    val availableLanguages: List<LanguageOptionDto>,
    val selectedVoice: String,
    val availableVoices: List<VoiceOptionDto>,
    val selectedAudioInput: String?,
    val availableAudioInputs: List<AudioDeviceDto>,
    val selectedAudioOutput: String?,
    val availableAudioOutputs: List<AudioDeviceDto>,
    val agentVersion: String = "1.0",
    val hardwareTruncated: Boolean = false
)
