package com.unip.didi.app.ui.screens.scan

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.unip.didi.app.ble.DiscoveredDevice
import com.unip.didi.app.ble.ScanFilter
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

class ScanViewModel(
    private val onStopScan: (() -> Unit)? = null
) : ViewModel() {
    private val _state = MutableStateFlow<ScanUiState>(ScanUiState.Idle)
    val state: StateFlow<ScanUiState> = _state.asStateFlow()

    private val devices = mutableListOf<DiscoveredDevice>()
    private var scanJob: Job? = null

    fun startScan() {
        devices.clear()
        _state.value = ScanUiState.Scanning(emptyList(), true)
        scanJob?.cancel()
        scanJob = viewModelScope.launch {
            delay(15_000)
            stopScan()
        }
    }

    fun onDeviceFound(device: DiscoveredDevice) {
        if (!ScanFilter.isDidiDevice(device.name)) return
        if (devices.any { it.address == device.address }) return
        devices.add(device)
        val current = _state.value
        if (current is ScanUiState.Scanning) {
            _state.value = current.copy(devices = devices.toList(), isScanning = current.isScanning)
        }
    }

    fun stopScan() {
        scanJob?.cancel()
        scanJob = null
        onStopScan?.invoke()
        val current = _state.value
        if (current is ScanUiState.Scanning) {
            _state.value = current.copy(isScanning = false)
        }
    }

    fun connect(device: DiscoveredDevice) {
        stopScan()
        _state.value = ScanUiState.Connecting(device)
    }

    fun onConnected(device: DiscoveredDevice) {
        _state.value = ScanUiState.Connected(device)
    }

    fun onError(message: String, canRetry: Boolean = true) {
        _state.value = ScanUiState.Error(message, canRetry)
    }

    fun reset() {
        scanJob?.cancel()
        scanJob = null
        devices.clear()
        _state.value = ScanUiState.Idle
    }
}
