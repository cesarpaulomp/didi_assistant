package com.unip.didi.app.ui.navigation

import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import com.unip.didi.app.ui.screens.scan.ScanDeviceScreen
import com.unip.didi.app.ui.screens.settings.DeviceSettingsScreen

@Composable
fun DidiApp() {
    var current by remember { mutableStateOf("scan") }
    when (current) {
        "scan" -> ScanDeviceScreen(onStartScan = {}, onConnect = { current = "settings" })
        "settings" -> DeviceSettingsScreen(onBack = { current = "scan" })
    }
}

@Composable
fun DidiNavHost(navController: Any? = null) {
    DidiApp()
}
