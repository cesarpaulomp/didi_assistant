package com.unip.didi.app.wifi

import org.junit.Assert.*
import org.junit.Test

class WifiSorterTest {
    @Test
    fun sort_byRssiDesc() {
        val nets = listOf(WifiNetwork("a", -70), WifiNetwork("b", -50))
        val sorted = WifiSorter.sort(nets)
        assertEquals("b", sorted[0].ssid)
    }

    @Test
    fun distinctBySsid() {
        val nets = listOf(WifiNetwork("a", -70), WifiNetwork("a", -50))
        assertEquals(1, WifiSorter.distinctBySsid(nets).size)
    }
}
