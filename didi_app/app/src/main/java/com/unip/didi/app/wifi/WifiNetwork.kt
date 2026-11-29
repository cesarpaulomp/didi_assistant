package com.unip.didi.app.wifi

data class WifiNetwork(
    val ssid: String,
    val rssi: Int,
    val isHidden: Boolean = false
)

object WifiSorter {
    fun sort(networks: List<WifiNetwork>): List<WifiNetwork> =
        networks.sortedByDescending { it.rssi }

    fun distinctBySsid(networks: List<WifiNetwork>): List<WifiNetwork> =
        networks.groupBy { it.ssid }.values.map { group -> group.maxBy { it.rssi } }

    fun prepare(networks: List<WifiNetwork>): List<WifiNetwork> =
        sort(distinctBySsid(networks.filter { it.ssid.isNotBlank() }))
}
