package com.unip.didi.app.ui.screens.settings

object SettingsMapper {
    fun toState(payload: SettingsPayload, current: DeviceSettingsState = DeviceSettingsState()): DeviceSettingsState {
        return current.copy(
            isLoading = false,
            deviceName = payload.deviceName,
            wifiSsid = payload.wifiSsid ?: "",
            wifiHasPassword = payload.wifiHasPassword,
            geminiIsConfigured = payload.geminiIsConfigured,
            selectedLanguage = payload.selectedLanguage,
            availableLanguages = payload.availableLanguages,
            selectedVoice = payload.selectedVoice,
            availableVoices = payload.availableVoices,
            selectedAudioInput = payload.selectedAudioInput,
            availableAudioInputs = payload.availableAudioInputs,
            selectedAudioOutput = payload.selectedAudioOutput,
            availableAudioOutputs = payload.availableAudioOutputs,
            agentVersion = payload.agentVersion,
            versionIncompatible = !AgentCatalogProvider.isCompatible(payload.agentVersion),
            hardwareTruncated = payload.hardwareTruncated,
            errorMessage = null
        )
    }
}
