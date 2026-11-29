package com.unip.didi.app.wifi

import org.junit.Assert.assertEquals
import org.junit.Test

class WifiPermissionsTest {
    @Test
    fun usesNearbyWifiDevicesFromAndroid13() {
        assertEquals("android.permission.NEARBY_WIFI_DEVICES", WifiPermissions.requiredPermission(33))
    }

    @Test
    fun usesFineLocationBeforeAndroid13() {
        assertEquals("android.permission.ACCESS_FINE_LOCATION", WifiPermissions.requiredPermission(32))
        assertEquals("android.permission.ACCESS_FINE_LOCATION", WifiPermissions.requiredPermission(24))
    }
}
