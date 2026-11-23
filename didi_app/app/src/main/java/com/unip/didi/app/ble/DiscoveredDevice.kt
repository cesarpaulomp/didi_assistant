package com.unip.didi.app.ble

data class DiscoveredDevice(
    val name: String,
    val address: String,
    val rssi: Int
)
