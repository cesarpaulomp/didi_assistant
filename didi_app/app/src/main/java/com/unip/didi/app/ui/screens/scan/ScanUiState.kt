package com.unip.didi.app.ui.screens.scan

import com.unip.didi.app.ble.DiscoveredDevice

sealed interface ScanUiState {
    object Idle : ScanUiState
    object RequestingPermissions : ScanUiState
    data class Scanning(
        val devices: List<DiscoveredDevice>,
        val isScanning: Boolean
    ) : ScanUiState
    data class Connecting(
        val targetDevice: DiscoveredDevice
    ) : ScanUiState
    data class Connected(
        val device: DiscoveredDevice
    ) : ScanUiState
    data class Error(
        val message: String,
        val canRetry: Boolean = true
    ) : ScanUiState
}
