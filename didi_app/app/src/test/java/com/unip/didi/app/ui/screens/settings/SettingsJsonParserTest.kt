package com.unip.didi.app.ui.screens.settings

import org.json.JSONException
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertThrows
import org.junit.Assert.assertTrue
import org.junit.Test

class SettingsJsonParserTest {
    private val stateJson = """
        {
          "version": "1.0",
          "deviceName": "Didi Sala",
          "wifi": { "ssid": "MinhaCasa_5G", "hasPassword": true },
          "gemini": { "isConfigured": true },
          "language": { "selected": "en-US" },
          "tts": { "selectedVoice": "pt-BR-Wavenet-A" },
          "audio": { "selectedInput": "hw:1,0", "selectedOutput": "hw:0,0" }
        }
    """.trimIndent()

    private val hardwareJson = """
        {
          "audioInputs": [ { "id": "hw:1,0", "name": "USB PnP Sound Device" } ],
          "audioOutputs": [
            { "id": "hw:0,0", "name": "Headphones" },
            { "id": "hw:0,1", "name": "HDMI Audio" }
          ],
          "truncated": true
        }
    """.trimIndent()

    @Test
    fun parsesStateAndHardwareIntoPayload() {
        val payload = SettingsJsonParser.parse(stateJson, hardwareJson)
        assertEquals("Didi Sala", payload.deviceName)
        assertEquals("MinhaCasa_5G", payload.wifiSsid)
        assertTrue(payload.wifiHasPassword)
        assertTrue(payload.geminiIsConfigured)
        assertEquals("en-US", payload.selectedLanguage)
        assertEquals("pt-BR-Wavenet-A", payload.selectedVoice)
        assertEquals("hw:1,0", payload.selectedAudioInput)
        assertEquals("hw:0,0", payload.selectedAudioOutput)
        assertEquals(listOf(AudioDeviceDto("hw:1,0", "USB PnP Sound Device")), payload.availableAudioInputs)
        assertEquals(2, payload.availableAudioOutputs.size)
        assertEquals("1.0", payload.agentVersion)
        assertTrue(payload.hardwareTruncated)
    }

    @Test
    fun languageAndVoiceCatalogsComeFromLocalProvider() {
        val payload = SettingsJsonParser.parse(stateJson, hardwareJson)
        assertEquals(AgentCatalogProvider.languages("1.0"), payload.availableLanguages)
        assertEquals(AgentCatalogProvider.voices("1.0"), payload.availableVoices)
    }

    @Test
    fun incompatibleVersionKeepsVersionAndEmptyCatalogs() {
        val json = stateJson.replace("\"version\": \"1.0\"", "\"version\": \"2.0\"")
        val payload = SettingsJsonParser.parse(json, hardwareJson)
        assertEquals("2.0", payload.agentVersion)
        assertTrue(payload.availableLanguages.isEmpty())
        assertTrue(payload.availableVoices.isEmpty())
    }

    @Test
    fun nullSelectionsAndEmptySsidBecomeNull() {
        val json = stateJson
            .replace("\"ssid\": \"MinhaCasa_5G\"", "\"ssid\": \"\"")
            .replace("\"selectedInput\": \"hw:1,0\"", "\"selectedInput\": null")
            .replace("\"selectedOutput\": \"hw:0,0\"", "\"selectedOutput\": null")
        val payload = SettingsJsonParser.parse(json, hardwareJson)
        assertNull(payload.wifiSsid)
        assertNull(payload.selectedAudioInput)
        assertNull(payload.selectedAudioOutput)
    }

    @Test
    fun missingOptionalFieldsUseDefaults() {
        val minimalState = """
            {
              "version": "1.0",
              "wifi": {},
              "gemini": {},
              "language": {},
              "tts": {},
              "audio": {}
            }
        """.trimIndent()
        val minimalHardware = """{"audioInputs": [], "audioOutputs": []}"""
        val payload = SettingsJsonParser.parse(minimalState, minimalHardware)
        assertEquals("", payload.deviceName)
        assertNull(payload.wifiSsid)
        assertFalse(payload.wifiHasPassword)
        assertFalse(payload.geminiIsConfigured)
        assertEquals("pt-BR", payload.selectedLanguage)
        assertEquals("", payload.selectedVoice)
        assertFalse(payload.hardwareTruncated)
    }

    @Test
    fun unknownLanguageFallsBackToSupportedScope() {
        val json = stateJson.replace("\"selected\": \"en-US\"", "\"selected\": \"fr-FR\"")
        val payload = SettingsJsonParser.parse(json, hardwareJson)
        assertEquals("pt-BR", payload.selectedLanguage)
    }

    @Test
    fun unknownVoiceFallsBackToSupportedScope() {
        val json = stateJson.replace(
            "\"selectedVoice\": \"pt-BR-Wavenet-A\"",
            "\"selectedVoice\": \"en-US-Wavenet-D\""
        )
        val payload = SettingsJsonParser.parse(json, hardwareJson)
        assertEquals("pt-BR-Wavenet-A", payload.selectedVoice)
    }

    @Test
    fun blankVoiceIsPreserved() {
        val json = stateJson.replace(
            "\"selectedVoice\": \"pt-BR-Wavenet-A\"",
            "\"selectedVoice\": \"\""
        )
        val payload = SettingsJsonParser.parse(json, hardwareJson)
        assertEquals("", payload.selectedVoice)
    }

    @Test
    fun incompatibleVersionKeepsSelectionsWithoutCatalog() {
        val json = stateJson
            .replace("\"version\": \"1.0\"", "\"version\": \"2.0\"")
            .replace("\"selected\": \"en-US\"", "\"selected\": \"fr-FR\"")
            .replace(
                "\"selectedVoice\": \"pt-BR-Wavenet-A\"",
                "\"selectedVoice\": \"en-US-Wavenet-D\""
            )
        val payload = SettingsJsonParser.parse(json, hardwareJson)
        assertEquals("fr-FR", payload.selectedLanguage)
        assertEquals("en-US-Wavenet-D", payload.selectedVoice)
    }

    @Test
    fun missingVersionThrows() {
        val json = stateJson.replace("\"version\": \"1.0\",", "")
        assertThrows(JSONException::class.java) { SettingsJsonParser.parse(json, hardwareJson) }
    }

    @Test
    fun missingRequiredStateBlockThrows() {
        val json = stateJson.replace("\"wifi\"", "\"wifiX\"")
        assertThrows(JSONException::class.java) { SettingsJsonParser.parse(json, hardwareJson) }
    }

    @Test
    fun missingHardwareListThrows() {
        val json = """{"audioInputs": []}"""
        assertThrows(JSONException::class.java) { SettingsJsonParser.parse(stateJson, json) }
    }

    @Test
    fun invalidStateJsonThrows() {
        assertThrows(JSONException::class.java) { SettingsJsonParser.parse("{invalid", hardwareJson) }
    }

    @Test
    fun invalidHardwareJsonThrows() {
        assertThrows(JSONException::class.java) { SettingsJsonParser.parse(stateJson, "{invalid") }
    }
}
