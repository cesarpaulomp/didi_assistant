package com.unip.didi.app.ui.screens.settings

import org.junit.Assert.*
import org.junit.Test

class DeviceNameValidatorTest {
    @Test
    fun valid() {
        assertTrue(DeviceNameValidator.isValid("Didi Sala"))
        assertFalse(DeviceNameValidator.isValid("ab"))
        assertFalse(DeviceNameValidator.isValid("a".repeat(25)))
    }

    @Test
    fun trimsBeforeChecking() {
        assertFalse(DeviceNameValidator.isValid("  ab  "))
        assertTrue(DeviceNameValidator.isValid("  abc  "))
    }

    @Test
    fun boundariesAreInclusive() {
        assertTrue(DeviceNameValidator.isValid("abc"))
        assertTrue(DeviceNameValidator.isValid("a".repeat(24)))
        assertFalse(DeviceNameValidator.isValid(""))
    }

    @Test
    fun errorForReturnsNullWhenValid() {
        assertEquals(null, DeviceNameValidator.errorFor("Didi Sala"))
    }

    @Test
    fun errorForReturnsMessageWhenInvalid() {
        assertEquals(DeviceNameValidator.MESSAGE, DeviceNameValidator.errorFor("ab"))
        assertEquals(DeviceNameValidator.MESSAGE, DeviceNameValidator.errorFor("a".repeat(25)))
    }
}

class SettingsMapperTest {
    @Test
    fun mapsPayload() {
        val payload = SettingsPayload(
            deviceName = "Didi Sala",
            wifiSsid = "SSID",
            wifiHasPassword = true,
            geminiIsConfigured = true,
            selectedLanguage = "en-US",
            availableLanguages = listOf(LanguageOptionDto("en-US", "English")),
            selectedVoice = "v1",
            availableVoices = listOf(VoiceOptionDto("v1", "Voz")),
            selectedAudioInput = "hw:1,0",
            availableAudioInputs = listOf(AudioDeviceDto("hw:1,0", "Mic")),
            selectedAudioOutput = "hw:0,0",
            availableAudioOutputs = listOf(AudioDeviceDto("hw:0,0", "Out"))
        )
        val state = SettingsMapper.toState(payload)
        assertEquals("Didi Sala", state.deviceName)
        assertEquals("SSID", state.wifiSsid)
        assertTrue(state.wifiHasPassword)
        assertTrue(state.geminiIsConfigured)
        assertEquals("en-US", state.selectedLanguage)
        assertEquals("v1", state.selectedVoice)
        assertEquals("hw:1,0", state.selectedAudioInput)
        assertEquals("hw:0,0", state.selectedAudioOutput)
        assertFalse(state.isLoading)
    }
}

class SettingsPayloadBuilderTest {
    @Test
    fun buildsAndOmitsEmptySecrets() {
        val state = DeviceSettingsState(
            deviceName = "Didi Sala",
            wifiSsid = "SSID",
            wifiPassword = "",
            geminiApiKey = "",
            selectedLanguage = "pt-BR",
            selectedVoice = "v1",
            selectedAudioInput = "hw:1,0",
            selectedAudioOutput = "hw:0,0"
        )
        val map = SettingsPayloadBuilder.build(state)
        assertEquals("Didi Sala", map["deviceName"])
        val wifi = map["wifi"] as Map<*, *>
        assertEquals("SSID", wifi["ssid"])
        assertFalse(wifi.containsKey("password"))
        assertFalse(map.containsKey("gemini"))
    }

    @Test
    fun includesSecretsWhenProvided() {
        val state = DeviceSettingsState(
            wifiSsid = "SSID",
            wifiPassword = "pass",
            geminiApiKey = "key"
        )
        val map = SettingsPayloadBuilder.build(state)
        val wifi = map["wifi"] as Map<*, *>
        assertEquals("pass", wifi["password"])
        assertEquals(mapOf("apiKey" to "key"), map["gemini"])
    }
}
