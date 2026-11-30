package com.unip.didi.app.ble

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class GattValidatorTest {
    private val serviceUuid = BleUuids.SERVICE_UUID
    private val settingsUuid = BleUuids.SETTINGS_CHARACTERISTIC_UUID
    private val audioUuid = BleUuids.AUDIO_TEST_CHARACTERISTIC_UUID
    private val hardwareUuid = BleUuids.HARDWARE_CHARACTERISTIC_UUID

    private fun characteristics(vararg uuids: String): Map<String, Set<String>> =
        mapOf(serviceUuid to uuids.toSet())

    @Test
    fun validAcceptsServiceWithSettingsAndAudioCharacteristics() {
        assertNull(GattValidator.validate(characteristics(settingsUuid, audioUuid)))
    }

    @Test
    fun hardwareCharacteristicIsNotRequired() {
        assertNull(GattValidator.validate(characteristics(settingsUuid, audioUuid)))
    }

    @Test
    fun validateIgnoresUuidCase() {
        val result = GattValidator.validate(
            mapOf(serviceUuid.lowercase() to setOf(settingsUuid.lowercase(), audioUuid.lowercase()))
        )
        assertNull(result)
    }

    @Test
    fun validateRejectsMissingService() {
        val result = GattValidator.validate(
            mapOf("0000180a-0000-1000-8000-00805f9b34fb" to setOf(settingsUuid, audioUuid))
        )
        assertEquals("Servico do assistente Didi nao encontrado", result)
    }

    @Test
    fun validateRejectsMissingSettingsCharacteristic() {
        assertEquals(
            "Caracteristica de configuracao nao encontrada",
            GattValidator.validate(characteristics(audioUuid, hardwareUuid))
        )
    }

    @Test
    fun validateRejectsMissingAudioTestCharacteristic() {
        assertEquals(
            "Caracteristica de teste de audio nao encontrada",
            GattValidator.validate(characteristics(settingsUuid))
        )
    }

    @Test
    fun validateRejectsEmptyDevice() {
        assertEquals("Servico do assistente Didi nao encontrado", GattValidator.validate(emptyMap()))
    }

    @Test
    fun failureMessageForGatt133() {
        assertEquals(
            "Falha de conexao BLE (GATT 133). Tente novamente",
            GattValidator.failureMessage(133)
        )
    }

    @Test
    fun failureMessageForOtherStatus() {
        assertEquals("Falha na conexao BLE (codigo 8)", GattValidator.failureMessage(8))
    }

    @Test
    fun constantsMatchSpec() {
        assertEquals(512, GattValidator.MTU)
        assertEquals(10_000L, GattValidator.CONNECT_TIMEOUT_MS)
        assertEquals(10_000L, GattValidator.READ_TIMEOUT_MS)
        assertEquals(5_000L, GattValidator.AUDIO_TIMEOUT_MS)
        assertEquals("0000D1D4-0000-1000-8000-00805F9B34FB", audioUuid)
    }
}
