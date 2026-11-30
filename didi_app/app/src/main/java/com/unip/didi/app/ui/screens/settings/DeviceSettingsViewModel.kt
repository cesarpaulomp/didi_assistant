package com.unip.didi.app.ui.screens.settings

import androidx.lifecycle.ViewModel
import com.unip.didi.app.ble.GattValidator
import com.unip.didi.app.wifi.WifiNetwork
import com.unip.didi.app.wifi.WifiSorter
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import org.json.JSONException

class DeviceSettingsViewModel(
    private val onLog: (String) -> Unit = {}
) : ViewModel() {
    private val _state = MutableStateFlow(DeviceSettingsState())
    val state: StateFlow<DeviceSettingsState> = _state.asStateFlow()

    fun startLoading() {
        _state.value = DeviceSettingsState(isLoading = true, loadId = _state.value.loadId)
    }

    fun onSettingsJson(stateJson: String, hardwareJson: String) {
        val current = _state.value
        _state.value = try {
            val loaded = SettingsMapper.toState(SettingsJsonParser.parse(stateJson, hardwareJson), current)
            loaded.copy(loadId = current.loadId + 1)
        } catch (e: JSONException) {
            onLog("Falha ao interpretar configuracoes (state=${stateJson.length} chars, hardware=${hardwareJson.length} chars): ${e.message}")
            current.copy(isLoading = false, errorMessage = LOAD_ERROR)
        }
    }

    fun onLoadError(message: String) {
        _state.value = _state.value.copy(isLoading = false, errorMessage = message)
    }

    fun onWifiScanResults(networks: List<WifiNetwork>) {
        _state.value = _state.value.copy(
            wifiNetworks = WifiSorter.prepare(networks),
            wifiScanError = null
        )
    }

    fun onWifiScanError(message: String) {
        _state.value = _state.value.copy(wifiScanError = message)
    }

    fun prepareSave(form: DeviceSettingsState): String? {
        if (_state.value.versionIncompatible) {
            onSaveError(VERSION_INCOMPATIBLE)
            return null
        }
        val nameError = if (form.deviceName.isNotBlank()) DeviceNameValidator.errorFor(form.deviceName) else null
        if (nameError != null) {
            onSaveError(nameError)
            return null
        }
        val json = SettingsJsonWriter.toJson(SettingsPayloadBuilder.build(form))
        if (json.toByteArray(Charsets.UTF_8).size > MAX_PAYLOAD_BYTES) {
            onSaveError(PAYLOAD_TOO_LARGE)
            return null
        }
        _state.value = _state.value.copy(
            isSaving = true,
            saveError = null,
            saveSuccess = false,
            nameChangedOnSave = false
        )
        return json
    }

    fun onSaveResponse(json: String, form: DeviceSettingsState) {
        when (val result = SaveResponseParser.parse(json)) {
            SaveResult.Success -> {
                val trimmed = form.deviceName.trim()
                val changed = trimmed.isNotEmpty() && trimmed != _state.value.deviceName
                _state.value = _state.value.copy(
                    isSaving = false,
                    saveSuccess = true,
                    saveError = null,
                    deviceName = if (trimmed.isNotEmpty()) trimmed else _state.value.deviceName,
                    nameChangedOnSave = changed
                )
            }
            is SaveResult.Failure -> onSaveError(result.message)
        }
    }

    fun onSaveInterrupted() {
        _state.value = _state.value.copy(isSaving = false, saveSuccess = false, saveError = SAVE_INTERRUPTED)
    }

    fun onSaveError(message: String) {
        _state.value = _state.value.copy(isSaving = false, saveSuccess = false, saveError = message)
    }

    companion object {
        const val LOAD_ERROR = "Falha ao ler configuracoes"
        const val PAYLOAD_TOO_LARGE = "Configuracoes muito grandes para envio BLE"
        const val SAVE_INTERRUPTED = "Conexao perdida durante o envio. Sera reenviado ao reconectar ao mesmo assistente"
        const val VERSION_INCOMPATIBLE = "Versao do assistente nao suportada por este aplicativo. Atualize o app"
        private const val ATT_WRITE_OVERHEAD = 3
        const val MAX_PAYLOAD_BYTES = GattValidator.MTU - ATT_WRITE_OVERHEAD
    }
}
