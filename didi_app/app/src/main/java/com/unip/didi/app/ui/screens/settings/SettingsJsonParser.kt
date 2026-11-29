package com.unip.didi.app.ui.screens.settings

import org.json.JSONArray
import org.json.JSONException
import org.json.JSONObject

object SettingsJsonParser {
    @Throws(JSONException::class)
    fun parse(stateJson: String, hardwareJson: String): SettingsPayload {
        val state = JSONObject(stateJson)
        val hardware = JSONObject(hardwareJson)
        val version = state.getString("version")
        val wifi = state.getJSONObject("wifi")
        val gemini = state.getJSONObject("gemini")
        val language = state.getJSONObject("language")
        val tts = state.getJSONObject("tts")
        val audio = state.getJSONObject("audio")

        return SettingsPayload(
            deviceName = state.optString("deviceName", ""),
            wifiSsid = nullableString(wifi, "ssid"),
            wifiHasPassword = wifi.optBoolean("hasPassword", false),
            geminiIsConfigured = gemini.optBoolean("isConfigured", false),
            selectedLanguage = language.optString("selected", "pt-BR"),
            availableLanguages = AgentCatalogProvider.languages(version),
            selectedVoice = tts.optString("selectedVoice", ""),
            availableVoices = AgentCatalogProvider.voices(version),
            selectedAudioInput = nullableString(audio, "selectedInput"),
            availableAudioInputs = hardware.getJSONArray("audioInputs").devices(),
            selectedAudioOutput = nullableString(audio, "selectedOutput"),
            availableAudioOutputs = hardware.getJSONArray("audioOutputs").devices(),
            agentVersion = version,
            hardwareTruncated = hardware.optBoolean("truncated", false)
        )
    }

    private fun nullableString(obj: JSONObject, key: String): String? {
        return if (obj.isNull(key)) null else obj.optString(key, "").ifEmpty { null }
    }

    private fun JSONArray.devices(): List<AudioDeviceDto> =
        (0 until length()).map { index ->
            val item = getJSONObject(index)
            AudioDeviceDto(item.getString("id"), item.getString("name"))
        }
}
