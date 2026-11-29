package com.unip.didi.app.ble

object GattValidator {
    const val MTU = 512
    const val CONNECT_TIMEOUT_MS = 10_000L
    const val READ_TIMEOUT_MS = 10_000L
    const val SAVE_TIMEOUT_MS = 30_000L

    private const val GATT_ERROR_133 = 133

    fun validate(characteristicsByService: Map<String, Set<String>>): String? {
        val characteristics = characteristicsByService.entries
            .firstOrNull { it.key.equals(BleUuids.SERVICE_UUID, ignoreCase = true) }
            ?.value
            ?: return "Servico do assistente Didi nao encontrado"
        val hasSettings = characteristics.any {
            it.equals(BleUuids.SETTINGS_CHARACTERISTIC_UUID, ignoreCase = true)
        }
        return if (hasSettings) null else "Caracteristica de configuracao nao encontrada"
    }

    fun failureMessage(status: Int): String {
        return if (status == GATT_ERROR_133) {
            "Falha de conexao BLE (GATT 133). Tente novamente"
        } else {
            "Falha na conexao BLE (codigo $status)"
        }
    }
}
