package com.unip.didi.app.ble

import org.junit.Assert.*
import org.junit.Test

class PermissionHelperTest {
    @Test
    fun requiredPermissions_notEmpty() {
        assertTrue(PermissionHelper.requiredPermissions().isNotEmpty())
    }

    @Test
    fun requiresLocationServices_returnsBoolean() {
        // just ensure no crash
        PermissionHelper.requiresLocationServices()
    }
}

class RssiIndicatorTest {
    @Test
    fun levels() {
        assertEquals("Otimo", RssiIndicator.level(-50))
        assertEquals("Bom", RssiIndicator.level(-70))
        assertEquals("Fraco", RssiIndicator.level(-80))
    }
}
