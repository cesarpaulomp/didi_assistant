package com.unip.didi.app.ui.screens.permission

import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Button
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.unip.didi.app.ble.PermissionGate

@Composable
fun PermissionGateScreen(
    gate: PermissionGate,
    onRequestPermissions: () -> Unit = {},
    onOpenAppSettings: () -> Unit = {},
    onEnableBluetooth: () -> Unit = {},
    onEnableLocation: () -> Unit = {}
) {
    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(24.dp)
    ) {
        when (gate) {
            PermissionGate.NotSupported -> {
                Text("Este aparelho nao possui suporte a Bluetooth LE.")
            }
            is PermissionGate.RequestPermission -> {
                Text("O Didi precisa de permissao de Bluetooth e localizacao para encontrar o assistente.")
                if (gate.permanentlyDenied) {
                    Text("A permissao foi negada. Abra as configuracoes do app para conceder.")
                    Button(onClick = onOpenAppSettings) { Text("Abrir Configuracoes do App") }
                }
                Button(onClick = onRequestPermissions) { Text("Conceder Permissoes") }
            }
            PermissionGate.EnableBluetooth -> {
                Text("Ative o Bluetooth para buscar os assistentes.")
                Button(onClick = onEnableBluetooth) { Text("Ativar Bluetooth") }
            }
            PermissionGate.EnableLocation -> {
                Text("Ative a localizacao (GPS) para buscar dispositivos neste Android.")
                Button(onClick = onEnableLocation) { Text("Ativar Localizacao") }
            }
            PermissionGate.Ready -> Unit
        }
    }
}
