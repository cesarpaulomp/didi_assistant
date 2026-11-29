package com.unip.didi.app.ui.screens.settings

object DeviceNameValidator {
    const val MESSAGE = "O nome deve ter entre 3 e 24 caracteres"

    fun isValid(name: String): Boolean {
        val trimmed = name.trim()
        return trimmed.length in 3..24
    }

    fun errorFor(name: String): String? = if (isValid(name)) null else MESSAGE
}
