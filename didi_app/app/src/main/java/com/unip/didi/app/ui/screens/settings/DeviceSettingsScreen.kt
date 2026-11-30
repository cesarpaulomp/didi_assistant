package com.unip.didi.app.ui.screens.settings

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.IconButton
import androidx.compose.material3.ModalBottomSheet
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TopAppBar
// no icons dependency
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.text.input.VisualTransformation
import androidx.compose.ui.unit.dp
import com.unip.didi.app.wifi.WifiNetwork

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun DeviceSettingsScreen(
    state: DeviceSettingsState = DeviceSettingsState(),
    onBack: () -> Unit = {},
    onReload: () -> Unit = {},
    onScanWifi: () -> Unit = {},
    onSave: (DeviceSettingsState) -> Unit = {},
    audioTestState: AudioTestState = AudioTestState.Idle,
    onTestAudio: () -> Unit = {}
) {
    var local by remember(state.loadId) { mutableStateOf(state) }
    var showWifiSheet by remember { mutableStateOf(false) }
    var passwordVisible by remember { mutableStateOf(false) }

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
                .verticalScroll(rememberScrollState())
        ) {
            if (state.isLoading) {
                CircularProgressIndicator()
                return@Column
            }
            state.errorMessage?.let { message ->
                Text(message)
                Button(onClick = onReload) { Text("Recarregar Configuracoes") }
                return@Column
            }

            if (state.versionIncompatible) {
                Text("Versao do assistente (${state.agentVersion}) nao suportada por este aplicativo. Atualize o app para configurar.")
                return@Column
            }
            if (state.hardwareTruncated) {
                Text("Algumas opcoes de audio foram omitidas pelo assistente por limite de tamanho.")
            }

            val nameError = DeviceNameValidator.errorFor(local.deviceName)
            OutlinedTextField(
                value = local.deviceName,
                onValueChange = { local = local.copy(deviceName = it) },
                label = { Text("Nome do dispositivo") },
                isError = nameError != null,
                supportingText = {
                    Text(nameError ?: "Nome com o qual o assistente sera visto pelo Bluetooth")
                }
            )
            OutlinedTextField(
                value = local.wifiSsid,
                onValueChange = { local = local.copy(wifiSsid = it) },
                label = { Text("SSID Wi-Fi") }
            )
            Button(onClick = {
                onScanWifi()
                showWifiSheet = true
            }) {
                Text("Selecionar rede Wi-Fi")
            }
            OutlinedTextField(
                value = local.wifiPassword,
                onValueChange = { local = local.copy(wifiPassword = it) },
                label = { Text("Senha Wi-Fi") },
                placeholder = {
                    if (local.wifiHasPassword) Text("•••••••• (Salva)")
                },
                visualTransformation = if (passwordVisible) {
                    VisualTransformation.None
                } else {
                    PasswordVisualTransformation()
                }
            )
            TextButton(onClick = { passwordVisible = !passwordVisible }) {
                Text(if (passwordVisible) "Ocultar senha" else "Mostrar senha")
            }
            OutlinedTextField(
                value = local.geminiApiKey,
                onValueChange = { local = local.copy(geminiApiKey = it) },
                label = { Text("Chave API Gemini") },
                placeholder = {
                    if (local.geminiIsConfigured) {
                        Text("Chave configurada (deixe em branco para manter)")
                    }
                }
            )

            OptionSelector(
                label = "Idioma",
                selectedId = local.selectedLanguage,
                options = local.availableLanguages.map { it.code to it.name },
                onSelect = { local = local.copy(selectedLanguage = it) }
            )
            OptionSelector(
                label = "Voz",
                selectedId = local.selectedVoice,
                options = local.availableVoices.map { it.id to it.name },
                onSelect = { local = local.copy(selectedVoice = it) }
            )
            OptionSelector(
                label = "Microfone",
                selectedId = local.selectedAudioInput,
                options = local.availableAudioInputs.map { it.id to it.name },
                onSelect = { local = local.copy(selectedAudioInput = it) }
            )
            OptionSelector(
                label = "Saida de audio",
                selectedId = local.selectedAudioOutput,
                options = local.availableAudioOutputs.map { it.id to it.name },
                onSelect = { local = local.copy(selectedAudioOutput = it) }
            )

            val testing = audioTestState == AudioTestState.Testing || audioTestState == AudioTestState.Playing
            if (testing) CircularProgressIndicator()
            Button(onClick = onTestAudio, enabled = !testing) {
                Text(if (testing) "Tocando." else "Testar Saida de Audio")
            }
            when (val audio = audioTestState) {
                is AudioTestState.Success -> Text("Audio tocado com sucesso em ${audio.outputDevice}")
                is AudioTestState.Error -> Text("Erro ao tocar audio: ${audio.message}")
                else -> Unit
            }

            if (state.isSaving) {
                CircularProgressIndicator()
            } else {
                Button(onClick = { onSave(local) }) {
                    Text("Salvar configuracoes")
                }
            }
            state.saveError?.let { Text(it) }
            if (state.saveSuccess) {
                Text("Configuracoes salvas")
                if (state.nameChangedOnSave) {
                    Text("O anuncio Bluetooth agora usa o novo nome")
                }
            }
        }

        if (showWifiSheet) {
            ModalBottomSheet(onDismissRequest = { showWifiSheet = false }) {
                WifiNetworkList(
                    networks = state.wifiNetworks,
                    errorMessage = state.wifiScanError,
                    onSelect = { network ->
                        local = local.copy(wifiSsid = network.ssid)
                        showWifiSheet = false
                    }
                )
            }
        }
    }
}

@Composable
private fun OptionSelector(
    label: String,
    selectedId: String?,
    options: List<Pair<String, String>>,
    onSelect: (String) -> Unit
) {
    var expanded by remember { mutableStateOf(false) }
    val selectedName = options.firstOrNull { it.first == selectedId }?.second ?: (selectedId ?: "Nenhum")
    Box(modifier = Modifier.fillMaxWidth()) {
        Button(onClick = { expanded = true }) {
            Text("$label: $selectedName")
        }
        DropdownMenu(expanded = expanded, onDismissRequest = { expanded = false }) {
            options.forEach { (id, name) ->
                DropdownMenuItem(
                    text = { Text(name) },
                    onClick = {
                        onSelect(id)
                        expanded = false
                    }
                )
            }
        }
    }
}

@Composable
private fun WifiNetworkList(
    networks: List<WifiNetwork>,
    errorMessage: String?,
    onSelect: (WifiNetwork) -> Unit
) {
    Column(modifier = Modifier.padding(16.dp)) {
        when {
            errorMessage != null -> Text(errorMessage)
            networks.isEmpty() -> Text("Buscando redes Wi-Fi...")
            else -> networks.forEach { network ->
                Text(
                    text = "${network.ssid}  (${network.rssi} dBm)",
                    modifier = Modifier
                        .fillMaxWidth()
                        .clickable { onSelect(network) }
                        .padding(vertical = 12.dp)
                )
            }
        }
    }
}
