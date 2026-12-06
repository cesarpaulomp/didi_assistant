package com.unip.didi.app.ui.screens.settings

import com.unip.didi.app.wifi.WifiNetwork
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class DeviceSettingsViewModelTest {
    private val stateJson = """
        {
          "version": "1.0",
          "deviceName": "Didi Sala",
          "wifi": { "ssid": "Casa", "hasPassword": true },
          "gemini": { "isConfigured": false },
          "language": { "selected": "en-US" },
          "tts": { "selectedVoice": "pt-BR-Wavenet-A" },
          "audio": { "selectedInput": "hw:1,0", "selectedOutput": null }
        }
    """.trimIndent()

    private val hardwareJson = """{"audioInputs": [], "audioOutputs": [], "truncated": false}"""

    private fun loadedVm(): DeviceSettingsViewModel {
        val vm = DeviceSettingsViewModel()
        vm.onSettingsJson(stateJson, hardwareJson)
        return vm
    }

    @Test
    fun startLoadingSetsLoadingState() {
        val vm = DeviceSettingsViewModel()
        vm.startLoading()
        assertTrue(vm.state.value.isLoading)
    }

    @Test
    fun validJsonPopulatesState() {
        val vm = DeviceSettingsViewModel()
        vm.startLoading()
        vm.onSettingsJson(stateJson, hardwareJson)
        val state = vm.state.value
        assertFalse(state.isLoading)
        assertEquals("Didi Sala", state.deviceName)
        assertEquals("Casa", state.wifiSsid)
        assertTrue(state.wifiHasPassword)
        assertFalse(state.geminiIsConfigured)
        assertEquals("en-US", state.selectedLanguage)
        assertEquals("pt-BR-Wavenet-A", state.selectedVoice)
        assertEquals("hw:1,0", state.selectedAudioInput)
        assertNull(state.selectedAudioOutput)
        assertEquals("1.0", state.agentVersion)
        assertFalse(state.versionIncompatible)
        assertNull(state.errorMessage)
    }

    @Test
    fun catalogsAreResolvedLocallyFromVersion() {
        val state = loadedVm().state.value
        assertEquals(3, state.availableLanguages.size)
        assertEquals(3, state.availableVoices.size)
    }

    @Test
    fun incompatibleVersionFlagsStateAndKeepsVersion() {
        val vm = DeviceSettingsViewModel()
        vm.onSettingsJson(stateJson.replace("\"1.0\"", "\"2.0\""), hardwareJson)
        assertTrue(vm.state.value.versionIncompatible)
        assertEquals("2.0", vm.state.value.agentVersion)
    }

    @Test
    fun truncatedHardwareIsReflectedInState() {
        val vm = DeviceSettingsViewModel()
        vm.onSettingsJson(stateJson, """{"audioInputs": [], "audioOutputs": [], "truncated": true}""")
        assertTrue(vm.state.value.hardwareTruncated)
    }

    @Test
    fun invalidJsonSetsLoadError() {
        val vm = DeviceSettingsViewModel()
        vm.startLoading()
        vm.onSettingsJson("{nope", hardwareJson)
        val state = vm.state.value
        assertFalse(state.isLoading)
        assertEquals(DeviceSettingsViewModel.LOAD_ERROR, state.errorMessage)
    }

    @Test
    fun invalidJsonIsLoggedWithReason() {
        val logs = mutableListOf<String>()
        val vm = DeviceSettingsViewModel(onLog = { logs.add(it) })
        vm.onSettingsJson("{nope", "{}")
        assertEquals(1, logs.size)
        assertTrue(logs[0].startsWith("Falha ao interpretar configuracoes (state=5 chars, hardware=2 chars)"))
    }

    @Test
    fun readErrorSetsMessageAndReloadRecovers() {
        val vm = DeviceSettingsViewModel()
        vm.startLoading()
        vm.onLoadError("Tempo esgotado ao ler configuracoes")
        assertEquals("Tempo esgotado ao ler configuracoes", vm.state.value.errorMessage)
        assertFalse(vm.state.value.isLoading)

        vm.startLoading()
        assertTrue(vm.state.value.isLoading)
        assertNull(vm.state.value.errorMessage)
        vm.onSettingsJson(stateJson, hardwareJson)
        assertEquals("Didi Sala", vm.state.value.deviceName)
    }

    @Test
    fun successfulLoadBumpsLoadIdSoFormResyncs() {
        val vm = DeviceSettingsViewModel()
        assertEquals(0, vm.state.value.loadId)
        vm.startLoading()
        assertEquals(0, vm.state.value.loadId)
        vm.onSettingsJson(stateJson, hardwareJson)
        assertEquals(1, vm.state.value.loadId)
    }

    @Test
    fun failedLoadDoesNotBumpLoadId() {
        val vm = DeviceSettingsViewModel()
        vm.startLoading()
        vm.onSettingsJson("{nope", hardwareJson)
        assertEquals(0, vm.state.value.loadId)
    }

    @Test
    fun wifiScanResultsAreSortedAndKeepFormData() {
        val vm = loadedVm()
        vm.onWifiScanResults(
            listOf(WifiNetwork("fraca", -80), WifiNetwork("forte", -40), WifiNetwork("forte", -70))
        )
        val state = vm.state.value
        assertEquals(listOf("forte", "fraca"), state.wifiNetworks.map { it.ssid })
        assertNull(state.wifiScanError)
        assertEquals("Didi Sala", state.deviceName)
        assertEquals(1, state.loadId)
    }

    @Test
    fun wifiScanErrorIsKeptUntilNextSuccess() {
        val vm = DeviceSettingsViewModel()
        vm.onWifiScanError("Wi-Fi do smartphone desligado")
        assertEquals("Wi-Fi do smartphone desligado", vm.state.value.wifiScanError)
        vm.onWifiScanResults(listOf(WifiNetwork("casa", -50)))
        assertNull(vm.state.value.wifiScanError)
    }
}
