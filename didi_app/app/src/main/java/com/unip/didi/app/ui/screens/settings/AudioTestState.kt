package com.unip.didi.app.ui.screens.settings

import com.unip.didi.app.ble.AudioTestEvent
import com.unip.didi.app.ble.AudioTestProtocol

sealed interface AudioTestState {
    data object Idle : AudioTestState
    data object Testing : AudioTestState
    data object Playing : AudioTestState
    data class Success(val outputDevice: String) : AudioTestState
    data class Error(val message: String) : AudioTestState
}

object AudioTestReducer {
    fun start(): AudioTestState = AudioTestState.Testing

    fun onEvent(current: AudioTestState, event: AudioTestEvent): AudioTestState = when (event) {
        is AudioTestEvent.Playing -> AudioTestState.Playing
        is AudioTestEvent.Completed -> AudioTestState.Success(event.outputDevice)
        is AudioTestEvent.Failed -> AudioTestState.Error(event.message)
    }

    fun abort(message: String): AudioTestState = AudioTestState.Error(message)

    fun outputDeviceOrDefault(selectedOutput: String?): String =
        selectedOutput?.ifBlank { null } ?: AudioTestProtocol.DEFAULT_OUTPUT_DEVICE

    fun isBusy(state: AudioTestState): Boolean =
        state == AudioTestState.Testing || state == AudioTestState.Playing
}
