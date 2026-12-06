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

        val availableLanguages = AgentCatalogProvider.languages(version)
        val availableVoices = AgentCatalogProvider.voices(version)
        return SettingsPayload(
            deviceName = state.optString("deviceName", ""),
            wifiSsid = nullableString(wifi, "ssid"),
            wifiHasPassword = wifi.optBoolean("hasPassword", false),
            geminiIsConfigured = gemini.optBoolean("isConfigured", false),
            selectedLanguage = strictLanguage(language.optString("selected", "pt-BR"), availableLanguages),
            availableLanguages = availableLanguages,
            selectedVoice = strictVoice(tts.optString("selectedVoice", ""), availableVoices),
            availableVoices = availableVoices,
            selectedAudioInput = nullableString(audio, "selectedInput"),
            availableAudioInputs = hardware.getJSONArray("audioInputs").devices(),
            selectedAudioOutput = nullableString(audio, "selectedOutput"),
            availableAudioOutputs = hardware.getJSONArray("audioOutputs").devices(),
            agentVersion = version,
            hardwareTruncated = hardware.optBoolean("truncated", false)
        )
    }

    /**
     * App and agent serve exclusively the three languages of the local catalog
     * (see docs/device-configuration/info.md). A value returned by an agent
     * outside that scope falls back to the first supported language, so the
     * selector never shows an empty or unknown selection.
     */
    private fun strictLanguage(
        selected: String,
        available: List<LanguageOptionDto>
    ): String =
        if (available.isEmpty() || available.any { it.code == selected }) {
            selected
        } else {
            available.first().code
        }

    /**
     * Voices not present in the mirrored catalog (for example a voice from an
     * older agent) fall back to the first supported voice. Blank selections are
     * preserved so a missing `tts` block is not turned into an explicit POST.
     */
    private fun strictVoice(
        selected: String,
        available: List<VoiceOptionDto>
    ): String =
        if (selected.isBlank() || available.isEmpty() || available.any { it.id == selected }) {
            selected
        } else {
            available.first().id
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
