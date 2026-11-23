package com.unip.didi.app.ble

import android.os.Build

object PermissionHelper {
    fun requiredPermissions(): List<String> {
        return if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
            listOf("android.permission.BLUETOOTH_SCAN", "android.permission.BLUETOOTH_CONNECT")
        } else {
            listOf("android.permission.ACCESS_FINE_LOCATION")
        }
    }

    fun requiresLocationServices(): Boolean = Build.VERSION.SDK_INT < Build.VERSION_CODES.S
}
