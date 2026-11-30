package com.unip.didi.app.ble

import org.json.JSONException
import org.json.JSONObject

sealed interface AudioTestEvent {
    data class Playing(val outputDevice: String) : AudioTestEvent
    data class Completed(val outputDevice: String) : AudioTestEvent
    data class Failed(val message: String) : AudioTestEvent
}

object AudioTestProtocol {
    const val DEFAULT_OUTPUT_DEVICE = "hw:0,0"
    const val INVALID_RESPONSE = "Resposta invalida do dispositivo"

    fun playCommand(outputDevice: String): String = JSONObject()
        .put("action", "play_test_sound")
        .put("outputDevice", outputDevice)
        .toString()

    fun parseNotification(json: String): AudioTestEvent {
        return try {
            val root = JSONObject(json)
            when (root.optString("status")) {
                "playing" -> AudioTestEvent.Playing(root.optString("outputDevice", DEFAULT_OUTPUT_DEVICE))
                "completed" -> AudioTestEvent.Completed(root.optString("outputDevice", DEFAULT_OUTPUT_DEVICE))
                "error" -> AudioTestEvent.Failed(root.optString("message", INVALID_RESPONSE))
                else -> AudioTestEvent.Failed(INVALID_RESPONSE)
            }
        } catch (_: JSONException) {
            AudioTestEvent.Failed(INVALID_RESPONSE)
        }
    }
}
