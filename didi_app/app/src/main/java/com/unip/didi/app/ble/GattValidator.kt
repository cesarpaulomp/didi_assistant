package com.unip.didi.app.ble

object GattValidator {
    const val MTU = 512
    const val CONNECT_TIMEOUT_MS = 10_000L
    const val READ_TIMEOUT_MS = 10_000L
    const val SAVE_TIMEOUT_MS = 30_000L
    const val AUDIO_TIMEOUT_MS = 5_000L
    const val AUDIO_NO_RESPONSE = "Sem resposta do dispositivo. Verifique a conexao BLE."

    private const val GATT_ERROR_133 = 133

    fun validate(characteristicsByService: Map<String, Set<String>>): String? {
        val characteristics = characteristicsByService.entries
            .firstOrNull { it.key.equals(BleUuids.SERVICE_UUID, ignoreCase = true) }
            ?.value
            ?: return "Servico do assistente Didi nao encontrado"
        val hasSettings = characteristics.any {
            it.equals(BleUuids.SETTINGS_CHARACTERISTIC_UUID, ignoreCase = true)
        }
        val hasAudioTest = characteristics.any {
            it.equals(BleUuids.AUDIO_TEST_CHARACTERISTIC_UUID, ignoreCase = true)
        }
        return when {
            !hasSettings -> "Caracteristica de configuracao nao encontrada"
            !hasAudioTest -> "Caracteristica de teste de audio nao encontrada"
            else -> null
        }
    }

    fun failureMessage(status: Int): String {
        return if (status == GATT_ERROR_133) {
            "Falha de conexao BLE (GATT 133). Tente novamente"
        } else {
            "Falha na conexao BLE (codigo $status)"
        }
    }
}
