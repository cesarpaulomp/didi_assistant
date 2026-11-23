package com.unip.didi.app.ui.screens.settings

import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Button
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
// no icons dependency
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun DeviceSettingsScreen(
    state: DeviceSettingsState = DeviceSettingsState(),
    onBack: () -> Unit = {},
    onSave: (DeviceSettingsState) -> Unit = {}
) {
    var local by remember { mutableStateOf(state) }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Configuracoes") },
                navigationIcon = {
                    IconButton(onClick = onBack) {
                        Text("<")
                    }
                }
            )
        }
    ) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(16.dp)
        ) {
            OutlinedTextField(
                value = local.deviceName,
                onValueChange = { local = local.copy(deviceName = it) },
                label = { Text("Nome do dispositivo") }
            )
            OutlinedTextField(
                value = local.wifiSsid,
                onValueChange = { local = local.copy(wifiSsid = it) },
                label = { Text("SSID Wi-Fi") }
            )
            OutlinedTextField(
                value = local.wifiPassword,
                onValueChange = { local = local.copy(wifiPassword = it) },
                label = { Text("Senha Wi-Fi") }
            )
            OutlinedTextField(
                value = local.geminiApiKey,
                onValueChange = { local = local.copy(geminiApiKey = it) },
                label = { Text("Chave API Gemini") }
            )
            Button(onClick = { onSave(local) }) {
                Text("Salvar configuracoes")
            }
        }
    }
}
