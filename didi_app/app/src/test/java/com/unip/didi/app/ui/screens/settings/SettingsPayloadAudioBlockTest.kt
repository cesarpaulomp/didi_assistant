package com.unip.didi.app.ui.screens.settings

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class SettingsPayloadAudioBlockTest {
    @Test
    fun buildsUnifiedAudioBlockWithBothSelections() {
        val map = SettingsPayloadBuilder.build(
            DeviceSettingsState(selectedAudioInput = "hw:1,0", selectedAudioOutput = "hw:0,0")
        )
        assertEquals(mapOf("selectedInput" to "hw:1,0", "selectedOutput" to "hw:0,0"), map["audio"])
    }

    @Test
    fun onlyInputSelectedKeepsOnlyInputKey() {
        val map = SettingsPayloadBuilder.build(DeviceSettingsState(selectedAudioInput = "hw:1,0"))
        assertEquals(mapOf("selectedInput" to "hw:1,0"), map["audio"])
    }

    @Test
    fun onlyOutputSelectedKeepsOnlyOutputKey() {
        val map = SettingsPayloadBuilder.build(DeviceSettingsState(selectedAudioOutput = "hw:0,0"))
        assertEquals(mapOf("selectedOutput" to "hw:0,0"), map["audio"])
    }

    @Test
    fun noAudioSelectionOmitsAudioBlock() {
        val map = SettingsPayloadBuilder.build(DeviceSettingsState())
        assertFalse(map.containsKey("audio"))
    }

    @Test
    fun legacyAudioKeysAreNoLongerSent() {
        val map = SettingsPayloadBuilder.build(
            DeviceSettingsState(selectedAudioInput = "hw:1,0", selectedAudioOutput = "hw:0,0")
        )
        assertFalse(map.containsKey("audioInput"))
        assertFalse(map.containsKey("audioOutput"))
        assertTrue(map.containsKey("audio"))
    }
}
