package com.unip.didi.app.ble

import android.Manifest
import android.bluetooth.BluetoothAdapter
import android.bluetooth.BluetoothManager
import android.bluetooth.le.ScanCallback
import android.bluetooth.le.ScanResult
import android.bluetooth.le.ScanSettings
import android.content.Context
import android.content.pm.PackageManager
import android.os.Build
import android.util.Log
import androidx.core.content.ContextCompat

class BleScanner(
    private val context: Context,
    private val onDeviceFound: (DiscoveredDevice) -> Unit,
    private val onError: (String) -> Unit
) {
    private val bluetoothManager: BluetoothManager? =
        context.getSystemService(Context.BLUETOOTH_SERVICE) as? BluetoothManager
    private val adapter: BluetoothAdapter? = bluetoothManager?.adapter
    private val scanner = adapter?.bluetoothLeScanner

    private val scanCallback = object : ScanCallback() {
        override fun onScanResult(callbackType: Int, result: ScanResult) {
            val device = result.device
            Log.d(TAG, "result addr=${device.address} name=${result.scanRecord?.deviceName} uuids=${result.scanRecord?.serviceUuids} rssi=${result.rssi}")
            var name = result.scanRecord?.deviceName ?: device.name
            val advertisesDidiService = result.scanRecord?.serviceUuids?.any {
                it.uuid.toString().equals(BleUuids.SERVICE_UUID, ignoreCase = true)
            } == true
            if (name.isNullOrBlank() && advertisesDidiService) {
                name = "Didi ${device.address}"
            }
            if (name.isNullOrBlank()) return
            onDeviceFound(DiscoveredDevice(name, device.address, result.rssi))
        }

        override fun onScanFailed(errorCode: Int) {
            Log.e(TAG, "scan failed code=$errorCode")
            onError("Falha no scan BLE (codigo $errorCode)")
        }
    }

    companion object {
        private const val TAG = "BleScanner"
    }

    fun isBluetoothEnabled(): Boolean = adapter?.isEnabled == true

    fun hasPermissions(): Boolean {
        return if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
            ContextCompat.checkSelfPermission(context, Manifest.permission.BLUETOOTH_SCAN) == PackageManager.PERMISSION_GRANTED &&
                ContextCompat.checkSelfPermission(context, Manifest.permission.BLUETOOTH_CONNECT) == PackageManager.PERMISSION_GRANTED
        } else {
            ContextCompat.checkSelfPermission(context, Manifest.permission.ACCESS_FINE_LOCATION) == PackageManager.PERMISSION_GRANTED
        }
    }

    fun start() {
        if (adapter == null || scanner == null) {
            onError("Bluetooth LE nao suportado neste dispositivo")
            return
        }
        if (!isBluetoothEnabled()) {
            onError("Bluetooth desligado")
            return
        }
        if (!hasPermissions()) {
            onError("Permissoes de Bluetooth nao concedidas")
            return
        }
        val settings = ScanSettings.Builder()
            .setScanMode(ScanSettings.SCAN_MODE_LOW_LATENCY)
            .build()
        Log.d(TAG, "startScan")
        try {
            scanner.startScan(null, settings, scanCallback)
        } catch (e: SecurityException) {
            onError("Sem permissao para escanear: ${e.message}")
        }
    }

    fun stop() {
        try {
            scanner?.stopScan(scanCallback)
        } catch (_: SecurityException) {
            // ignore
        }
    }
}