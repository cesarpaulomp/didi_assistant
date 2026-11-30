package com.unip.didi.app.ui.screens.settings

import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class SaveResponseParserTest {
    @Test
    fun successStatus() {
        assertEquals(SaveResult.Success, SaveResponseParser.parse("""{"status":"success"}"""))
    }

    @Test
    fun errorStatusKeepsMessage() {
        assertEquals(
            SaveResult.Failure("Falha ao conectar no Wi-Fi"),
            SaveResponseParser.parse("""{"status":"error","message":"Falha ao conectar no Wi-Fi"}""")
        )
    }

    @Test
    fun errorWithoutMessageUsesDefault() {
        assertEquals(
            SaveResult.Failure(SaveResponseParser.INVALID_RESPONSE),
            SaveResponseParser.parse("""{"status":"error"}""")
        )
    }

    @Test
    fun unknownStatusIsInvalid() {
        assertEquals(
            SaveResult.Failure(SaveResponseParser.INVALID_RESPONSE),
            SaveResponseParser.parse("""{"status":"maybe"}""")
        )
    }

    @Test
    fun malformedJsonIsInvalid() {
        assertEquals(
            SaveResult.Failure(SaveResponseParser.INVALID_RESPONSE),
            SaveResponseParser.parse("{oops")
        )
    }
}

class SettingsJsonWriterTest {
    @Test
    fun serializesNestedMapsAndRoundTrips() {
        val json = SettingsJsonWriter.toJson(
            mapOf(
                "deviceName" to "Didi Sala",
                "wifi" to mapOf("ssid" to "Casa", "password" to "senha")
            )
        )
        val parsed = JSONObject(json)
        assertEquals("Didi Sala", parsed.getString("deviceName"))
        assertEquals("senha", parsed.getJSONObject("wifi").getString("password"))
    }
}

class DeviceSettingsSaveTest {
    private val stateJson = """
        {
          "version": "1.0",
          "deviceName": "Didi Sala",
          "wifi": { "ssid": "Casa", "hasPassword": true },
          "gemini": { "isConfigured": false },
          "language": { "selected": "pt-BR" },
          "tts": { "selectedVoice": "v1" },
          "audio": { "selectedInput": "hw:1,0", "selectedOutput": "hw:0,0" }
        }
    """.trimIndent()

    private val hardwareJson = """{"audioInputs": [], "audioOutputs": [], "truncated": false}"""

    private fun loadedVm(): DeviceSettingsViewModel {
        val vm = DeviceSettingsViewModel()
        vm.onSettingsJson(stateJson, hardwareJson)
        return vm
    }

    private fun form(name: String = "Didi Sala", password: String = "") = DeviceSettingsState(
        deviceName = name,
        wifiSsid = "Casa",
        wifiPassword = password,
        selectedLanguage = "pt-BR",
        selectedVoice = "v1",
        selectedAudioInput = "hw:1,0",
        selectedAudioOutput = "hw:0,0"
    )

    @Test
    fun prepareSaveReturnsJsonAndMarksSaving() {
        val vm = loadedVm()
        val json = vm.prepareSave(form())
        assertTrue(json != null && json.contains("\"deviceName\":\"Didi Sala\""))
        assertTrue(vm.state.value.isSaving)
        assertNull(vm.state.value.saveError)
    }

    @Test
    fun blankNameIsOmittedAndAllowed() {
        val vm = loadedVm()
        val json = vm.prepareSave(form(name = ""))
        assertTrue(json != null && !json.contains("deviceName"))
    }

    @Test
    fun invalidNameBlocksSave() {
        val vm = loadedVm()
        assertNull(vm.prepareSave(form(name = "ab")))
        assertEquals(DeviceNameValidator.MESSAGE, vm.state.value.saveError)
        assertFalse(vm.state.value.isSaving)
    }

    @Test
    fun oversizedPayloadBlocksSave() {
        val vm = loadedVm()
        assertNull(vm.prepareSave(form(password = "x".repeat(600))))
        assertEquals(DeviceSettingsViewModel.PAYLOAD_TOO_LARGE, vm.state.value.saveError)
    }

    @Test
    fun incompatibleAgentVersionBlocksSave() {
        val vm = DeviceSettingsViewModel()
        vm.onSettingsJson(stateJson.replace("\"1.0\"", "\"2.0\""), hardwareJson)
        assertNull(vm.prepareSave(form()))
        assertEquals(DeviceSettingsViewModel.VERSION_INCOMPATIBLE, vm.state.value.saveError)
        assertFalse(vm.state.value.isSaving)
    }

    @Test
    fun successResponseMarksSavedAndFlagsNameChange() {
        val vm = loadedVm()
        vm.prepareSave(form(name = "Didi Escritorio"))
        vm.onSaveResponse("""{"status":"success"}""", form(name = "Didi Escritorio"))
        val state = vm.state.value
        assertFalse(state.isSaving)
        assertTrue(state.saveSuccess)
        assertTrue(state.nameChangedOnSave)
        assertEquals("Didi Escritorio", state.deviceName)
    }

    @Test
    fun successWithSameNameDoesNotFlagChange() {
        val vm = loadedVm()
        vm.prepareSave(form())
        vm.onSaveResponse("""{"status":"success"}""", form())
        assertTrue(vm.state.value.saveSuccess)
        assertFalse(vm.state.value.nameChangedOnSave)
    }

    @Test
    fun errorResponseKeepsDeviceMessage() {
        val vm = loadedVm()
        vm.prepareSave(form())
        vm.onSaveResponse("""{"status":"error","message":"Senha Wi-Fi incorreta"}""", form())
        val state = vm.state.value
        assertFalse(state.isSaving)
        assertFalse(state.saveSuccess)
        assertEquals("Senha Wi-Fi incorreta", state.saveError)
    }

    @Test
    fun transportErrorSetsSaveError() {
        val vm = loadedVm()
        vm.prepareSave(form())
        vm.onSaveError("Conexao perdida durante o envio")
        assertEquals("Conexao perdida durante o envio", vm.state.value.saveError)
        assertFalse(vm.state.value.isSaving)
    }

    @Test
    fun interruptedSaveKeepsSavingOffAndExplainsResend() {
        val vm = loadedVm()
        vm.prepareSave(form())
        vm.onSaveInterrupted()
        assertFalse(vm.state.value.isSaving)
        assertFalse(vm.state.value.saveSuccess)
        assertEquals(DeviceSettingsViewModel.SAVE_INTERRUPTED, vm.state.value.saveError)
    }

    @Test
    fun newSaveClearsPreviousError() {
        val vm = loadedVm()
        vm.onSaveError("erro antigo")
        vm.prepareSave(form())
        assertNull(vm.state.value.saveError)
    }
}
