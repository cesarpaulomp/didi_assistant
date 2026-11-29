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

    @Test
    fun distinctBySsidKeepsStrongestSignal() {
        val nets = listOf(WifiNetwork("a", -70), WifiNetwork("a", -50), WifiNetwork("a", -60))
        val result = WifiSorter.distinctBySsid(nets)
        assertEquals(listOf(WifiNetwork("a", -50)), result)
    }

    @Test
    fun prepareRemovesBlankSsidDeduplicatesAndSorts() {
        val nets = listOf(
            WifiNetwork("", -10),
            WifiNetwork("   ", -20),
            WifiNetwork("fraca", -80),
            WifiNetwork("forte", -40),
            WifiNetwork("forte", -70)
        )
        val result = WifiSorter.prepare(nets)
        assertEquals(listOf("forte", "fraca"), result.map { it.ssid })
        assertEquals(-40, result.first().rssi)
    }
}
