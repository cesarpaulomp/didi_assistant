package com.unip.didi.app.ble

import org.junit.Assert.assertEquals
import org.junit.Test

class PermissionGateEvaluatorTest {
    private fun evaluate(
        ble: Boolean = true,
        granted: Boolean = true,
        permanent: Boolean = false,
        bt: Boolean = true,
        locationRequired: Boolean = false,
        location: Boolean = true
    ) = PermissionGateEvaluator.evaluate(ble, granted, permanent, bt, locationRequired, location)

    @Test
    fun bleUnsupportedStopsFirst() {
        assertEquals(PermissionGate.NotSupported, evaluate(ble = false, granted = false, bt = false))
    }

    @Test
    fun missingPermissionAsksForRationale() {
        assertEquals(PermissionGate.RequestPermission(false), evaluate(granted = false))
    }

    @Test
    fun permanentlyDeniedPermissionIsFlagged() {
        assertEquals(PermissionGate.RequestPermission(true), evaluate(granted = false, permanent = true))
    }

    @Test
    fun permissionsComeBeforeBluetoothBecauseEnableRequiresConnect() {
        assertEquals(PermissionGate.RequestPermission(false), evaluate(granted = false, bt = false))
    }

    @Test
    fun bluetoothOffAsksToEnable() {
        assertEquals(PermissionGate.EnableBluetooth, evaluate(bt = false))
    }

    @Test
    fun legacyApiRequiresLocationEnabled() {
        assertEquals(PermissionGate.EnableLocation, evaluate(locationRequired = true, location = false))
    }

    @Test
    fun legacyApiWithLocationOnIsReady() {
        assertEquals(PermissionGate.Ready, evaluate(locationRequired = true, location = true))
    }

    @Test
    fun modernApiIgnoresLocationState() {
        assertEquals(PermissionGate.Ready, evaluate(locationRequired = false, location = false))
    }
}
