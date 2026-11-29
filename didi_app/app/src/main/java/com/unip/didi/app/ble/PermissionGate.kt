package com.unip.didi.app.ble

sealed interface PermissionGate {
    data object NotSupported : PermissionGate
    data class RequestPermission(val permanentlyDenied: Boolean) : PermissionGate
    data object EnableBluetooth : PermissionGate
    data object EnableLocation : PermissionGate
    data object Ready : PermissionGate
}

object PermissionGateEvaluator {
    fun evaluate(
        bleSupported: Boolean,
        permissionsGranted: Boolean,
        permanentlyDenied: Boolean,
        bluetoothEnabled: Boolean,
        locationRequired: Boolean,
        locationEnabled: Boolean
    ): PermissionGate = when {
        !bleSupported -> PermissionGate.NotSupported
        !permissionsGranted -> PermissionGate.RequestPermission(permanentlyDenied)
        !bluetoothEnabled -> PermissionGate.EnableBluetooth
        locationRequired && !locationEnabled -> PermissionGate.EnableLocation
        else -> PermissionGate.Ready
    }
}
