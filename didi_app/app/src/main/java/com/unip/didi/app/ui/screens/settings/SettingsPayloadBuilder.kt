package com.unip.didi.app.ui.screens.settings

object SettingsPayloadBuilder {
    fun build(state: DeviceSettingsState): Map<String, Any?> {
        val result = mutableMapOf<String, Any?>()
        if (state.deviceName.isNotBlank()) result["deviceName"] = state.deviceName.trim()
        val wifi = mutableMapOf<String, Any?>()
        if (state.wifiSsid.isNotBlank()) wifi["ssid"] = state.wifiSsid.trim()
        if (state.wifiPassword.isNotBlank()) wifi["password"] = state.wifiPassword
        if (wifi.isNotEmpty()) result["wifi"] = wifi
        if (state.geminiApiKey.isNotBlank()) result["gemini"] = mapOf("apiKey" to state.geminiApiKey)
        if (state.selectedLanguage.isNotBlank()) result["language"] = state.selectedLanguage
        if (state.selectedVoice.isNotBlank()) result["tts"] = mapOf("selectedVoice" to state.selectedVoice)
        val audio = mutableMapOf<String, Any?>()
        if (state.selectedAudioInput != null) audio["selectedInput"] = state.selectedAudioInput
        if (state.selectedAudioOutput != null) audio["selectedOutput"] = state.selectedAudioOutput
        if (audio.isNotEmpty()) result["audio"] = audio
        return result
    }
}
