package com.unip.didi.app.ble

object RssiIndicator {
    fun level(rssi: Int): String = when {
        rssi >= -60 -> "Otimo"
        rssi >= -75 -> "Bom"
        else -> "Fraco"
    }
}
