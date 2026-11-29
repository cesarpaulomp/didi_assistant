package com.unip.didi.app.ui.navigation

import android.Manifest
import android.content.pm.PackageManager
import android.os.Build
import android.util.Log
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.platform.LocalContext
import com.unip.didi.app.ble.BleScanner
import com.unip.didi.app.ble.GattConnector
import com.unip.didi.app.ble.PermissionHelper
import com.unip.didi.app.ui.screens.scan.ScanDeviceScreen
import com.unip.didi.app.ui.screens.scan.ScanUiState
import com.unip.didi.app.ui.screens.scan.ScanViewModel
import com.unip.didi.app.ui.screens.settings.DeviceSettingsScreen
import com.unip.didi.app.ui.screens.settings.DeviceSettingsViewModel
import com.unip.didi.app.wifi.WifiPermissions
import com.unip.didi.app.wifi.WifiScanner
import androidx.core.content.ContextCompat

@Composable
fun DidiApp() {
    val context = LocalContext.current
    var current by remember { mutableStateOf("scan") }
    var scannerRef: BleScanner? by remember { mutableStateOf(null) }
    val viewModel = remember {
        ScanViewModel(onStopScan = { scannerRef?.stop() })
    }
    val state by viewModel.state.collectAsState()
    val connector = remember(context) { GattConnector(context) }
    val settingsViewModel = remember {
        DeviceSettingsViewModel(onLog = { message -> Log.e("DidiSettings", message) })
    }
    val settingsState by settingsViewModel.state.collectAsState()

    val loadSettings = {
        settingsViewModel.startLoading()
        connector.readSettings(
            onResult = { json -> settingsViewModel.onSettingsJson(json) },
            onError = { message -> settingsViewModel.onLoadError(message) }
        )
    }

    LaunchedEffect(state) {
        if (state is ScanUiState.Connected) current = "settings"
    }

    LaunchedEffect(current) {
        if (current == "settings") loadSettings()
    }

    val wifiScanner = remember(context) { WifiScanner(context) }
    DisposableEffect(wifiScanner) {
        onDispose { wifiScanner.stop() }
    }
    val wifiPermission = remember { WifiPermissions.requiredPermission(Build.VERSION.SDK_INT) }
    val startWifiScan = {
        wifiScanner.scan(
            onResult = { networks -> settingsViewModel.onWifiScanResults(networks) },
            onError = { message -> settingsViewModel.onWifiScanError(message) }
        )
    }
    val wifiLauncher = rememberLauncherForActivityResult(
        ActivityResultContracts.RequestPermission()
    ) { granted ->
        if (granted) {
            startWifiScan()
        } else {
            settingsViewModel.onWifiScanError("Permissao necessaria para listar redes Wi-Fi")
        }
    }
    val onScanWifi = {
        if (ContextCompat.checkSelfPermission(context, wifiPermission) == PackageManager.PERMISSION_GRANTED) {
            startWifiScan()
        } else {
            wifiLauncher.launch(wifiPermission)
        }
    }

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
                connector.connect(
                    address = device.address,
                    onReady = { viewModel.onConnected(device) },
                    onFailure = { message -> viewModel.onError(message, true) }
                )
            }
        )
        "settings" -> DeviceSettingsScreen(
            state = settingsState,
            onBack = {
                connector.close()
                viewModel.reset()
                current = "scan"
            },
            onReload = loadSettings,
            onScanWifi = onScanWifi,
            onSave = { form ->
                settingsViewModel.prepareSave(form)?.let { json ->
                    connector.writeSettings(
                        payload = json.toByteArray(Charsets.UTF_8),
                        onResponse = { response -> settingsViewModel.onSaveResponse(response, form) },
                        onError = { message -> settingsViewModel.onSaveError(message) }
                    )
                }
            }
        )
    }
}

@Composable
fun DidiNavHost(navController: Any? = null) {
    DidiApp()
}