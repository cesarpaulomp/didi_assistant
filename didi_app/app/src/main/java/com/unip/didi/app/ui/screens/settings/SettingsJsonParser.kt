package com.unip.didi.app.ui.screens.settings

import org.json.JSONArray
import org.json.JSONException
import org.json.JSONObject

object SettingsJsonParser {
    @Throws(JSONException::class)
    fun parse(json: String): SettingsPayload {
        val root = JSONObject(json)
        val wifi = root.getJSONObject("wifi")
        val gemini = root.getJSONObject("gemini")
        val language = root.getJSONObject("language")
        val tts = root.getJSONObject("tts")
        val audioInput = root.getJSONObject("audioInput")
        val audioOutput = root.getJSONObject("audioOutput")

        return SettingsPayload(
            deviceName = root.optString("deviceName", ""),
            wifiSsid = nullableString(wifi, "ssid"),
            wifiHasPassword = wifi.optBoolean("hasPassword", false),
            geminiIsConfigured = gemini.optBoolean("isConfigured", false),
            selectedLanguage = language.optString("selected", "pt-BR"),
            availableLanguages = language.getJSONArray("available").objects().map {
                LanguageOptionDto(it.getString("code"), it.getString("name"))
            },
            selectedVoice = tts.optString("selectedVoice", ""),
            availableVoices = tts.getJSONArray("availableVoices").objects().map {
                VoiceOptionDto(it.getString("id"), it.getString("name"))
            },
            selectedAudioInput = nullableString(audioInput, "selectedDevice"),
            availableAudioInputs = audioInput.getJSONArray("availableDevices").objects().map {
                AudioDeviceDto(it.getString("id"), it.getString("name"))
            },
            selectedAudioOutput = nullableString(audioOutput, "selectedDevice"),
            availableAudioOutputs = audioOutput.getJSONArray("availableDevices").objects().map {
                AudioDeviceDto(it.getString("id"), it.getString("name"))
            }
        )
    }

    private fun nullableString(obj: JSONObject, key: String): String? {
        return if (obj.isNull(key)) null else obj.optString(key, "").ifEmpty { null }
    }

    private fun JSONArray.objects(): List<JSONObject> =
        (0 until length()).map { getJSONObject(it) }
}
