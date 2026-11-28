package com.unip.didi.app.ui.navigation

import android.Manifest
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.platform.LocalContext
import com.unip.didi.app.ble.BleScanner
import com.unip.didi.app.ble.PermissionHelper
import com.unip.didi.app.ui.screens.scan.ScanDeviceScreen
import com.unip.didi.app.ui.screens.scan.ScanUiState
import com.unip.didi.app.ui.screens.scan.ScanViewModel
import com.unip.didi.app.ui.screens.settings.DeviceSettingsScreen

@Composable
fun DidiApp() {
    val context = LocalContext.current
    var current by remember { mutableStateOf("scan") }
    var scannerRef: BleScanner? by remember { mutableStateOf(null) }
    val viewModel = remember {
        ScanViewModel(onStopScan = { scannerRef?.stop() })
    }
    val state by viewModel.state.collectAsState()

    val permissions = remember { PermissionHelper.requiredPermissions() }
    val launcher = rememberLauncherForActivityResult(
        ActivityResultContracts.RequestMultiplePermissions()
    ) { result ->
        val allGranted = result.values.all { it }
        if (allGranted) {
            viewModel.reset()
            viewModel.startScan()
            scannerRef?.start()
        } else {
            viewModel.onError("Permissoes de Bluetooth nao concedidas", true)
        }
    }

    val scanner = remember(context) {
        BleScanner(
            context = context,
            onDeviceFound = { device -> viewModel.onDeviceFound(device) },
            onError = { msg -> viewModel.onError(msg, true) }
        ).also { scannerRef = it }
    }

    when (current) {
        "scan" -> ScanDeviceScreen(
            state = state,
            onStartScan = {
                if (!scanner.hasPermissions()) {
                    launcher.launch(permissions.toTypedArray())
                } else {
                    scanner.stop()
                    viewModel.reset()
                    viewModel.startScan()
                    scanner.start()
                }
            },
            onConnect = { device ->
                scanner.stop()
                viewModel.connect(device)
                current = "settings"
            }
        )
        "settings" -> DeviceSettingsScreen(onBack = { current = "scan" })
    }
}

@Composable
fun DidiNavHost(navController: Any? = null) {
    DidiApp()
}