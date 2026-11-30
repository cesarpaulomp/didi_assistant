package com.unip.didi.app.ui.navigation

import android.Manifest
import android.app.Activity
import android.bluetooth.BluetoothAdapter
import android.bluetooth.BluetoothManager
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.location.LocationManager
import android.net.Uri
import android.os.Build
import android.provider.Settings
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
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalLifecycleOwner
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import com.unip.didi.app.ble.BleScanner
import com.unip.didi.app.ble.GattConnector
import com.unip.didi.app.ble.PermissionGate
import com.unip.didi.app.ble.PermissionGateEvaluator
import com.unip.didi.app.ble.PermissionHelper
import com.unip.didi.app.ui.screens.permission.PermissionGateScreen
import com.unip.didi.app.ui.screens.scan.ScanDeviceScreen
import com.unip.didi.app.ui.screens.scan.ScanUiState
import com.unip.didi.app.ui.screens.scan.ScanViewModel
import com.unip.didi.app.ui.screens.settings.AudioTestState
import com.unip.didi.app.ui.screens.settings.AudioTestReducer
import com.unip.didi.app.ui.screens.settings.DeviceSettingsScreen
import com.unip.didi.app.ui.screens.settings.DeviceSettingsState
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
    val settingsViewModel = remember {
        DeviceSettingsViewModel(onLog = { message -> Log.e("DidiSettings", message) })
    }
    val settingsState by settingsViewModel.state.collectAsState()
    var connectedAddress by remember { mutableStateOf<String?>(null) }
    var saveInFlight by remember { mutableStateOf<DeviceSettingsState?>(null) }
    var pendingSave by remember { mutableStateOf<PendingSave?>(null) }
    var audioTestState by remember { mutableStateOf<AudioTestState>(AudioTestState.Idle) }
    val connector = remember(context) {
        GattConnector(context, onWriteInterrupted = {
            settingsViewModel.onSaveInterrupted()
            val address = connectedAddress
            val form = saveInFlight
            if (form != null && address != null) pendingSave = PendingSave(form, address)
            saveInFlight = null
        })
    }

    val loadSettings = {
        settingsViewModel.startLoading()
        connector.readSettings(
            onResult = { stateJson, hardwareJson -> settingsViewModel.onSettingsJson(stateJson, hardwareJson) },
            onError = { message -> settingsViewModel.onLoadError(message) }
        )
    }

    val saveSettings: (DeviceSettingsState) -> Unit = { form ->
        settingsViewModel.prepareSave(form)?.let { json ->
            saveInFlight = form
            connector.writeSettings(
                payload = json.toByteArray(Charsets.UTF_8),
                onResponse = { response ->
                    saveInFlight = null
                    settingsViewModel.onSaveResponse(response, form)
                },
                onError = { message ->
                    saveInFlight = null
                    settingsViewModel.onSaveError(message)
                }
            )
        }
    }

    LaunchedEffect(state) {
        if (state is ScanUiState.Connected) current = "settings"
    }

    LaunchedEffect(current) {
        if (current == "settings") loadSettings()
    }

    LaunchedEffect(settingsState.loadId) {
        val pending = pendingSave
        if (pending != null && settingsState.loadId > 0 && settingsState.errorMessage == null) {
            pendingSave = null
            if (pending.address == connectedAddress) saveSettings(pending.form)
        }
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

    val activity = context as? Activity
    val lifecycleOwner = LocalLifecycleOwner.current
    var gateTick by remember { mutableStateOf(0) }
    DisposableEffect(lifecycleOwner) {
        val observer = LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_RESUME) gateTick++
        }
        lifecycleOwner.lifecycle.addObserver(observer)
        onDispose { lifecycleOwner.lifecycle.removeObserver(observer) }
    }
    var permissionRequested by rememberSaveable { mutableStateOf(false) }
    val permissions = remember { PermissionHelper.requiredPermissions() }
    val bleSupported = context.packageManager.hasSystemFeature(PackageManager.FEATURE_BLUETOOTH_LE)
    val bluetoothEnabled = (context.getSystemService(Context.BLUETOOTH_SERVICE) as? BluetoothManager)
        ?.adapter?.isEnabled == true
    val permissionsGranted = permissions.all {
        ContextCompat.checkSelfPermission(context, it) == PackageManager.PERMISSION_GRANTED
    }
    val permanentlyDenied = permissionRequested && !permissionsGranted &&
        permissions.none { activity?.shouldShowRequestPermissionRationale(it) == true }
    val locationRequired = Build.VERSION.SDK_INT < Build.VERSION_CODES.S
    val locationEnabled = (context.getSystemService(Context.LOCATION_SERVICE) as? LocationManager)
        ?.isProviderEnabled(LocationManager.GPS_PROVIDER) == true
    val gate = PermissionGateEvaluator.evaluate(
        bleSupported = bleSupported,
        permissionsGranted = permissionsGranted,
        permanentlyDenied = permanentlyDenied,
        bluetoothEnabled = bluetoothEnabled,
        locationRequired = locationRequired,
        locationEnabled = locationEnabled
    )

    val permissionLauncher = rememberLauncherForActivityResult(
        ActivityResultContracts.RequestMultiplePermissions()
    ) { gateTick++ }
    val enableBluetoothLauncher = rememberLauncherForActivityResult(
        ActivityResultContracts.StartActivityForResult()
    ) { gateTick++ }
    val enableLocationLauncher = rememberLauncherForActivityResult(
        ActivityResultContracts.StartActivityForResult()
    ) { gateTick++ }

    val scanner = remember(context) {
        BleScanner(
            context = context,
            onDeviceFound = { device -> viewModel.onDeviceFound(device) },
            onError = { msg -> viewModel.onError(msg, true) }
        ).also { scannerRef = it }
    }

    LaunchedEffect(gate) {
        if (gate == PermissionGate.Ready && current == "scan") {
            viewModel.reset()
            viewModel.startScan()
            scanner.start()
        }
    }

    when (current) {
        "scan" -> if (gate != PermissionGate.Ready) {
            PermissionGateScreen(
                gate = gate,
                onRequestPermissions = {
                    permissionRequested = true
                    permissionLauncher.launch(permissions.toTypedArray())
                },
                onOpenAppSettings = {
                    context.startActivity(
                        Intent(
                            Settings.ACTION_APPLICATION_DETAILS_SETTINGS,
                            Uri.fromParts("package", context.packageName, null)
                        )
                    )
                },
                onEnableBluetooth = {
                    enableBluetoothLauncher.launch(Intent(BluetoothAdapter.ACTION_REQUEST_ENABLE))
                },
                onEnableLocation = {
                    enableLocationLauncher.launch(Intent(Settings.ACTION_LOCATION_SOURCE_SETTINGS))
                }
            )
        } else ScanDeviceScreen(
            state = state,
            onStartScan = {
                scanner.stop()
                viewModel.reset()
                viewModel.startScan()
                scanner.start()
            },
            onConnect = { device ->
                scanner.stop()
                viewModel.connect(device)
                connectedAddress = device.address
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
                audioTestState = AudioTestState.Idle
                current = "scan"
            },
            onReload = loadSettings,
            onScanWifi = onScanWifi,
            onSave = saveSettings,
            audioTestState = audioTestState,
            onTestAudio = {
                audioTestState = AudioTestReducer.start()
                connector.playTestSound(
                    outputDevice = AudioTestReducer.outputDeviceOrDefault(settingsState.selectedAudioOutput),
                    onEvent = { event -> audioTestState = AudioTestReducer.onEvent(audioTestState, event) },
                    onAbort = { message -> audioTestState = AudioTestReducer.abort(message) }
                )
            }
        )
    }
}

private data class PendingSave(val form: DeviceSettingsState, val address: String)

@Composable
fun DidiNavHost(navController: Any? = null) {
    DidiApp()
}