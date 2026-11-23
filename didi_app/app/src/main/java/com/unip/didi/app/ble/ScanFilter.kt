package com.unip.didi.app.ble

object ScanFilter {
    fun isDidiDevice(name: String?): Boolean {
        if (name.isNullOrBlank()) return false
        return name.startsWith(BleUuids.DEVICE_NAME_PREFIX, ignoreCase = true)
    }

    fun deduplicate(devices: List<DiscoveredDevice>): List<DiscoveredDevice> {
        val seen = mutableSetOf<String>()
        return devices.filter { seen.add(it.address) }
    }
}
