package com.unip.didi.app.ui.screens.settings

import com.unip.didi.app.wifi.WifiNetwork
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class DeviceSettingsViewModelTest {
    private val validJson = """
        {
          "deviceName": "Didi Sala",
          "wifi": { "ssid": "Casa", "hasPassword": true },
          "gemini": { "isConfigured": false },
          "language": { "selected": "en-US", "available": [] },
          "tts": { "selectedVoice": "v1", "availableVoices": [] },
          "audioInput": { "selectedDevice": "hw:1,0", "availableDevices": [] },
          "audioOutput": { "selectedDevice": null, "availableDevices": [] }
        }
    """.trimIndent()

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
        vm.onSettingsJson(validJson)
        val state = vm.state.value
        assertFalse(state.isLoading)
        assertEquals("Didi Sala", state.deviceName)
        assertEquals("Casa", state.wifiSsid)
        assertTrue(state.wifiHasPassword)
        assertFalse(state.geminiIsConfigured)
        assertEquals("en-US", state.selectedLanguage)
        assertEquals("v1", state.selectedVoice)
        assertEquals("hw:1,0", state.selectedAudioInput)
        assertEquals(null, state.errorMessage)
    }

    @Test
    fun invalidJsonSetsLoadError() {
        val vm = DeviceSettingsViewModel()
        vm.startLoading()
        vm.onSettingsJson("{nope")
        val state = vm.state.value
        assertFalse(state.isLoading)
        assertEquals(DeviceSettingsViewModel.LOAD_ERROR, state.errorMessage)
    }

    @Test
    fun invalidJsonIsLoggedWithReason() {
        val logs = mutableListOf<String>()
        val vm = DeviceSettingsViewModel(onLog = { logs.add(it) })
        vm.onSettingsJson("{nope")
        assertEquals(1, logs.size)
        assertTrue(logs[0].startsWith("Falha ao interpretar configuracoes (5 chars)"))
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
        assertEquals(null, vm.state.value.errorMessage)
        vm.onSettingsJson(validJson)
        assertEquals("Didi Sala", vm.state.value.deviceName)
    }

    @Test
    fun successfulLoadBumpsLoadIdSoFormResyncs() {
        val vm = DeviceSettingsViewModel()
        assertEquals(0, vm.state.value.loadId)
        vm.startLoading()
        assertEquals(0, vm.state.value.loadId)
        vm.onSettingsJson(validJson)
        assertEquals(1, vm.state.value.loadId)
    }

    @Test
    fun failedLoadDoesNotBumpLoadId() {
        val vm = DeviceSettingsViewModel()
        vm.startLoading()
        vm.onSettingsJson("{nope")
        assertEquals(0, vm.state.value.loadId)
    }

    @Test
    fun wifiScanResultsAreSortedAndKeepFormData() {
        val vm = DeviceSettingsViewModel()
        vm.onSettingsJson(validJson)
        vm.onWifiScanResults(
            listOf(WifiNetwork("fraca", -80), WifiNetwork("forte", -40), WifiNetwork("forte", -70))
        )
        val state = vm.state.value
        assertEquals(listOf("forte", "fraca"), state.wifiNetworks.map { it.ssid })
        assertEquals(null, state.wifiScanError)
        assertEquals("Didi Sala", state.deviceName)
        assertEquals(1, state.loadId)
    }

    @Test
    fun wifiScanErrorIsKeptUntilNextSuccess() {
        val vm = DeviceSettingsViewModel()
        vm.onWifiScanError("Wi-Fi do smartphone desligado")
        assertEquals("Wi-Fi do smartphone desligado", vm.state.value.wifiScanError)
        vm.onWifiScanResults(listOf(WifiNetwork("casa", -50)))
        assertEquals(null, vm.state.value.wifiScanError)
    }
}
