package com.unip.didi.app.ble

import android.Manifest
import android.app.Application
import android.bluetooth.BluetoothAdapter
import android.bluetooth.BluetoothManager
import android.content.Context
import android.os.Build
import androidx.test.core.app.ApplicationProvider
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.Shadows.shadowOf
import org.robolectric.annotation.Config

@RunWith(RobolectricTestRunner::class)
@Config(sdk = [34])
class BleScannerTest {
    private val context: Context = ApplicationProvider.getApplicationContext()
    private val adapter: BluetoothAdapter =
        (context.getSystemService(Context.BLUETOOTH_SERVICE) as BluetoothManager).adapter

    private fun scannerWithErrors(errors: MutableList<String>) = BleScanner(
        context = context,
        onDeviceFound = {},
        onError = { errors.add(it) }
    )

    @Test
    fun hasPermissionsIsFalseWhenNotGranted() {
        assertFalse(scannerWithErrors(mutableListOf()).hasPermissions())
    }

    @Test
    fun hasPermissionsIsTrueWhenGrantedOnModernAndroid() {
        val permissions = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
            arrayOf(Manifest.permission.BLUETOOTH_SCAN, Manifest.permission.BLUETOOTH_CONNECT)
        } else {
            arrayOf(Manifest.permission.ACCESS_FINE_LOCATION)
        }
        shadowOf(ApplicationProvider.getApplicationContext<Application>()).grantPermissions(*permissions)
        assertTrue(scannerWithErrors(mutableListOf()).hasPermissions())
    }

    @Test
    fun bluetoothOffReportsError() {
        shadowOf(adapter).setEnabled(false)
        val errors = mutableListOf<String>()
        scannerWithErrors(errors).start()
        assertEquals(listOf("Bluetooth desligado"), errors)
    }

    @Test
    fun missingPermissionsReportsError() {
        shadowOf(adapter).setEnabled(true)
        val errors = mutableListOf<String>()
        scannerWithErrors(errors).start()
        assertEquals(listOf("Permissoes de Bluetooth nao concedidas"), errors)
    }

    @Test
    fun isBluetoothEnabledReflectsAdapter() {
        shadowOf(adapter).setEnabled(true)
        assertTrue(scannerWithErrors(mutableListOf()).isBluetoothEnabled())
        shadowOf(adapter).setEnabled(false)
        assertFalse(scannerWithErrors(mutableListOf()).isBluetoothEnabled())
    }

    @Test
    fun stopWithoutScanIsSafe() {
        scannerWithErrors(mutableListOf()).stop()
    }
}
