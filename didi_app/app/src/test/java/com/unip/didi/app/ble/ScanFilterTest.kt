package com.unip.didi.app.ble

import org.junit.Assert.*
import org.junit.Test

class ScanFilterTest {
    @Test
    fun isDidiDevice_trueForPrefix() {
        assertTrue(ScanFilter.isDidiDevice("Didi Sala"))
        assertTrue(ScanFilter.isDidiDevice("didi assistant"))
    }

    @Test
    fun isDidiDevice_falseForOthers() {
        assertFalse(ScanFilter.isDidiDevice(null))
        assertFalse(ScanFilter.isDidiDevice(""))
        assertFalse(ScanFilter.isDidiDevice("Other"))
    }

    @Test
    fun deduplicate_byAddress() {
        val list = listOf(
            DiscoveredDevice("A", "00:1", -50),
            DiscoveredDevice("B", "00:1", -60),
            DiscoveredDevice("C", "00:2", -70)
        )
        assertEquals(2, ScanFilter.deduplicate(list).size)
    }
}
