package com.unip.didi.app.ui.screens.settings

import org.json.JSONException
import org.json.JSONObject

sealed interface SaveResult {
    data object Success : SaveResult
    data class Failure(val message: String) : SaveResult
}

object SaveResponseParser {
    const val INVALID_RESPONSE = "Resposta invalida do assistente"

    fun parse(json: String): SaveResult {
        return try {
            val root = JSONObject(json)
            when (root.optString("status")) {
                "success" -> SaveResult.Success
                "error" -> SaveResult.Failure(root.optString("message", INVALID_RESPONSE))
                else -> SaveResult.Failure(INVALID_RESPONSE)
            }
        } catch (_: JSONException) {
            SaveResult.Failure(INVALID_RESPONSE)
        }
    }
}

object SettingsJsonWriter {
    fun toJson(payload: Map<String, Any?>): String = JSONObject(payload).toString()
}
