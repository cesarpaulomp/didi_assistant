package com.unip.didi.app.ble

import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Test

class AudioTestProtocolTest {
    @Test
    fun playCommandCarriesActionAndOutputDevice() {
        val command = JSONObject(AudioTestProtocol.playCommand("hw:1,0"))
        assertEquals("play_test_sound", command.getString("action"))
        assertEquals("hw:1,0", command.getString("outputDevice"))
    }

    @Test
    fun parsesPlayingCompletedAndError() {
        assertEquals(
            AudioTestEvent.Playing("hw:0,0"),
            AudioTestProtocol.parseNotification("""{"status":"playing","outputDevice":"hw:0,0"}""")
        )
        assertEquals(
            AudioTestEvent.Completed("hw:1,0"),
            AudioTestProtocol.parseNotification("""{"status":"completed","outputDevice":"hw:1,0"}""")
        )
        assertEquals(
            AudioTestEvent.Failed("Falha ao inicializar dispositivo de audio hw:9,9"),
            AudioTestProtocol.parseNotification(
                """{"status":"error","message":"Falha ao inicializar dispositivo de audio hw:9,9"}"""
            )
        )
    }

    @Test
    fun missingOutputDeviceFallsBackToDefault() {
        assertEquals(
            AudioTestEvent.Playing(AudioTestProtocol.DEFAULT_OUTPUT_DEVICE),
            AudioTestProtocol.parseNotification("""{"status":"playing"}""")
        )
        assertEquals("hw:0,0", AudioTestProtocol.DEFAULT_OUTPUT_DEVICE)
    }

    @Test
    fun unknownStatusAndInvalidJsonAreFailures() {
        assertEquals(
            AudioTestEvent.Failed(AudioTestProtocol.INVALID_RESPONSE),
            AudioTestProtocol.parseNotification("""{"status":"weird"}""")
        )
        assertEquals(
            AudioTestEvent.Failed(AudioTestProtocol.INVALID_RESPONSE),
            AudioTestProtocol.parseNotification("{nope")
        )
    }

    @Test
    fun errorWithoutMessageUsesDefault() {
        assertEquals(
            AudioTestEvent.Failed(AudioTestProtocol.INVALID_RESPONSE),
            AudioTestProtocol.parseNotification("""{"status":"error"}""")
        )
    }
}
