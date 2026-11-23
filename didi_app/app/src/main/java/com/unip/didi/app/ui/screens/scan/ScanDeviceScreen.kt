package com.unip.didi.app.ui.screens.scan

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.Button
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.ElevatedCard
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.unip.didi.app.ble.DiscoveredDevice

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun ScanDeviceScreen(
    state: ScanUiState = ScanUiState.Idle,
    onStartScan: () -> Unit = {},
    onConnect: (DiscoveredDevice) -> Unit = {}
) {
    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Assistentes Disponiveis") },
                actions = {
                    Button(onClick = onStartScan) { Text("Buscar") }
                }
            )
        }
    ) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.Center
        ) {
            when (val s = state) {
                ScanUiState.Idle -> {
                    Text("Toque em buscar para iniciar o escaneamento")
                    Button(onClick = onStartScan) { Text("Buscar") }
                }
                is ScanUiState.Scanning -> {
                    if (s.devices.isEmpty()) {
                        Text("Nenhum assistente encontrado")
                    } else {
                        LazyColumn(modifier = Modifier.fillMaxSize()) {
                            items(s.devices) { device ->
                                ElevatedCard(modifier = Modifier.padding(8.dp)) {
                                    Column(modifier = Modifier.padding(16.dp)) {
                                        Text(device.name, style = MaterialTheme.typography.titleMedium)
                                        Text(device.address)
                                        Text("RSSI: ${device.rssi}")
                                        Button(onClick = { onConnect(device) }) {
                                            Text("Conectar")
                                        }
                                    }
                                }
                            }
                        }
                    }
                    if (s.isScanning) {
                        CircularProgressIndicator()
                    }
                }
                is ScanUiState.Connecting -> {
                    CircularProgressIndicator()
                    Text("Conectando a ${s.targetDevice.name}...")
                }
                is ScanUiState.Connected -> {
                    Text("Conectado a ${s.device.name}")
                }
                is ScanUiState.Error -> {
                    Text(s.message)
                    Button(onClick = onStartScan) { Text("Tentar novamente") }
                }
                ScanUiState.RequestingPermissions -> {
                    Text("Solicitando permissoes...")
                }
            }
        }
    }
}
