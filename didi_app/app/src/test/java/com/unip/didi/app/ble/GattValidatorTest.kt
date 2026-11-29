package com.unip.didi.app.ble

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class GattValidatorTest {
    private val serviceUuid = BleUuids.SERVICE_UUID
    private val settingsUuid = BleUuids.SETTINGS_CHARACTERISTIC_UUID

    @Test
    fun validAcceptsServiceWithSettingsCharacteristic() {
        val result = GattValidator.validate(mapOf(serviceUuid to setOf(settingsUuid)))
        assertNull(result)
    }

    @Test
    fun validateIgnoresUuidCase() {
        val result = GattValidator.validate(
            mapOf(serviceUuid.lowercase() to setOf(settingsUuid.lowercase()))
        )
        assertNull(result)
    }

    @Test
    fun validateRejectsMissingService() {
        val result = GattValidator.validate(mapOf("0000180a-0000-1000-8000-00805f9b34fb" to setOf(settingsUuid)))
        assertEquals("Servico do assistente Didi nao encontrado", result)
    }

    @Test
    fun validateRejectsMissingCharacteristic() {
        val result = GattValidator.validate(mapOf(serviceUuid to setOf("0000d1d3-0000-1000-8000-00805f9b34fb")))
        assertEquals("Caracteristica de configuracao nao encontrada", result)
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
    }
}
