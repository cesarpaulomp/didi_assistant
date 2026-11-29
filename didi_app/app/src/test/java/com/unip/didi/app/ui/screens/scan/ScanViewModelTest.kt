package com.unip.didi.app.ui.screens.scan

import com.unip.didi.app.ble.DiscoveredDevice
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.test.StandardTestDispatcher
import kotlinx.coroutines.test.resetMain
import kotlinx.coroutines.test.setMain
import org.junit.After
import org.junit.Assert.*
import org.junit.Before
import org.junit.Test

@OptIn(ExperimentalCoroutinesApi::class)
class ScanViewModelTest {
    private val dispatcher = StandardTestDispatcher()

    @Before
    fun setup() {
        Dispatchers.setMain(dispatcher)
    }

    @After
    fun tearDown() {
        Dispatchers.resetMain()
    }

    @Test
    fun startAndFindDevice() {
        val vm = ScanViewModel()
        vm.startScan()
        val state = vm.state.value as ScanUiState.Scanning
        assertTrue(state.isScanning)
        vm.onDeviceFound(DiscoveredDevice("Didi Sala", "00:1", -50))
        val updated = vm.state.value as ScanUiState.Scanning
        assertEquals(1, updated.devices.size)
    }

    @Test
    fun ignoresNonDidiAndDuplicates() {
        val vm = ScanViewModel()
        vm.startScan()
        vm.onDeviceFound(DiscoveredDevice("Other", "00:1", -50))
        vm.onDeviceFound(DiscoveredDevice("Didi Sala", "00:1", -50))
        vm.onDeviceFound(DiscoveredDevice("Didi Sala", "00:1", -60))
        val state = vm.state.value as ScanUiState.Scanning
        assertEquals(1, state.devices.size)
    }

    @Test
    fun connectSetsState() {
        val vm = ScanViewModel()
        vm.startScan()
        val dev = DiscoveredDevice("Didi Sala", "00:1", -50)
        vm.onDeviceFound(dev)
        vm.connect(dev)
        assertTrue(vm.state.value is ScanUiState.Connecting)
    }

    @Test
    fun connectedStateAfterHandshake() {
        val vm = ScanViewModel()
        vm.startScan()
        val dev = DiscoveredDevice("Didi Sala", "00:1", -50)
        vm.connect(dev)
        vm.onConnected(dev)
        assertEquals(ScanUiState.Connected(dev), vm.state.value)
    }

    @Test
    fun connectFailureGoesToRetryableError() {
        val vm = ScanViewModel()
        val dev = DiscoveredDevice("Didi Sala", "00:1", -50)
        vm.connect(dev)
        vm.onError("Tempo esgotado ao conectar", true)
        assertEquals(ScanUiState.Error("Tempo esgotado ao conectar", true), vm.state.value)
    }

    @Test
    fun errorAndReset() {
        val vm = ScanViewModel()
        vm.startScan()
        dispatcher.scheduler.advanceUntilIdle()
        vm.onError("fail", false)
        assertTrue(vm.state.value is ScanUiState.Error)
        vm.reset()
        assertEquals(ScanUiState.Idle, vm.state.value)
    }

    @Test
    fun stopScan() {
        val vm = ScanViewModel()
        vm.startScan()
        vm.stopScan()
        val state = vm.state.value as ScanUiState.Scanning
        assertFalse(state.isScanning)
    }
}
