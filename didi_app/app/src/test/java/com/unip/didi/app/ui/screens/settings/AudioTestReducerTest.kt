package com.unip.didi.app.ui.screens.settings

import com.unip.didi.app.ble.AudioTestEvent
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class AudioTestReducerTest {
    @Test
    fun startEntersTesting() {
        assertEquals(AudioTestState.Testing, AudioTestReducer.start())
    }

    @Test
    fun eventsMapToStates() {
        assertEquals(
            AudioTestState.Playing,
            AudioTestReducer.onEvent(AudioTestState.Testing, AudioTestEvent.Playing("hw:0,0"))
        )
        assertEquals(
            AudioTestState.Success("hw:0,0"),
            AudioTestReducer.onEvent(AudioTestState.Playing, AudioTestEvent.Completed("hw:0,0"))
        )
        assertEquals(
            AudioTestState.Error("boom"),
            AudioTestReducer.onEvent(AudioTestState.Playing, AudioTestEvent.Failed("boom"))
        )
    }

    @Test
    fun abortProducesError() {
        assertEquals(AudioTestState.Error("x"), AudioTestReducer.abort("x"))
    }

    @Test
    fun outputDeviceDefaultsToP2() {
        assertEquals("hw:0,0", AudioTestReducer.outputDeviceOrDefault(null))
        assertEquals("hw:0,0", AudioTestReducer.outputDeviceOrDefault(""))
        assertEquals("hw:0,0", AudioTestReducer.outputDeviceOrDefault("  "))
        assertEquals("hw:1,0", AudioTestReducer.outputDeviceOrDefault("hw:1,0"))
    }

    @Test
    fun busyOnlyWhileTestingOrPlaying() {
        assertFalse(AudioTestReducer.isBusy(AudioTestState.Idle))
        assertTrue(AudioTestReducer.isBusy(AudioTestState.Testing))
        assertTrue(AudioTestReducer.isBusy(AudioTestState.Playing))
        assertFalse(AudioTestReducer.isBusy(AudioTestState.Success("hw:0,0")))
    }
}
