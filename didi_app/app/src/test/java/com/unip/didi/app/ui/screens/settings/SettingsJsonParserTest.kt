package com.unip.didi.app.ui.screens.settings

import org.json.JSONException
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertThrows
import org.junit.Assert.assertTrue
import org.junit.Test

class SettingsJsonParserTest {
    private val specPayload = """
        {
          "deviceName": "Didi Sala",
          "wifi": { "ssid": "MinhaCasa_5G", "hasPassword": true },
          "gemini": { "isConfigured": true },
          "language": {
            "selected": "pt-BR",
            "available": [
              { "code": "pt-BR", "name": "Português (Brasil)" },
              { "code": "en-US", "name": "English (US)" }
            ]
          },
          "tts": {
            "selectedVoice": "pt-BR-Wavenet-A",
            "availableVoices": [ { "id": "pt-BR-Wavenet-A", "name": "Voz Feminina Padrão" } ]
          },
          "audioInput": {
            "selectedDevice": "hw:1,0",
            "availableDevices": [ { "id": "hw:1,0", "name": "USB PnP Sound Device (Microphone)" } ]
          },
          "audioOutput": {
            "selectedDevice": "hw:0,0",
            "availableDevices": [ { "id": "hw:0,0", "name": "Headphones (Saída P2 3.5mm)" } ]
          }
        }
    """.trimIndent()

    @Test
    fun parsesSpecPayload() {
        val payload = SettingsJsonParser.parse(specPayload)
        assertEquals("Didi Sala", payload.deviceName)
        assertEquals("MinhaCasa_5G", payload.wifiSsid)
        assertTrue(payload.wifiHasPassword)
        assertTrue(payload.geminiIsConfigured)
        assertEquals("pt-BR", payload.selectedLanguage)
        assertEquals(
            listOf(LanguageOptionDto("pt-BR", "Português (Brasil)"), LanguageOptionDto("en-US", "English (US)")),
            payload.availableLanguages
        )
        assertEquals("pt-BR-Wavenet-A", payload.selectedVoice)
        assertEquals(listOf(VoiceOptionDto("pt-BR-Wavenet-A", "Voz Feminina Padrão")), payload.availableVoices)
        assertEquals("hw:1,0", payload.selectedAudioInput)
        assertEquals(listOf(AudioDeviceDto("hw:1,0", "USB PnP Sound Device (Microphone)")), payload.availableAudioInputs)
        assertEquals("hw:0,0", payload.selectedAudioOutput)
        assertEquals(listOf(AudioDeviceDto("hw:0,0", "Headphones (Saída P2 3.5mm)")), payload.availableAudioOutputs)
    }

    @Test
    fun nullAndEmptySelectionsBecomeNull() {
        val json = specPayload
            .replace("\"ssid\": \"MinhaCasa_5G\"", "\"ssid\": null")
            .replace("\"selectedDevice\": \"hw:1,0\"", "\"selectedDevice\": null")
            .replace("\"selectedDevice\": \"hw:0,0\"", "\"selectedDevice\": \"\"")
        val payload = SettingsJsonParser.parse(json)
        assertNull(payload.wifiSsid)
        assertNull(payload.selectedAudioInput)
        assertNull(payload.selectedAudioOutput)
    }

    @Test
    fun missingOptionalFieldsUseDefaults() {
        val json = """
            {
              "wifi": {},
              "gemini": {},
              "language": { "available": [] },
              "tts": { "availableVoices": [] },
              "audioInput": { "availableDevices": [] },
              "audioOutput": { "availableDevices": [] }
            }
        """.trimIndent()
        val payload = SettingsJsonParser.parse(json)
        assertEquals("", payload.deviceName)
        assertNull(payload.wifiSsid)
        assertFalse(payload.wifiHasPassword)
        assertFalse(payload.geminiIsConfigured)
        assertEquals("pt-BR", payload.selectedLanguage)
        assertEquals("", payload.selectedVoice)
    }

    @Test
    fun missingRequiredBlockThrows() {
        val json = specPayload.replace("\"wifi\"", "\"wifiX\"")
        assertThrows(JSONException::class.java) { SettingsJsonParser.parse(json) }
    }

    @Test
    fun invalidJsonThrows() {
        assertThrows(JSONException::class.java) { SettingsJsonParser.parse("{invalid") }
    }
}
