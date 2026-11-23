package com.unip.didi.app.ui.screens.settings

object DeviceNameValidator {
    fun isValid(name: String): Boolean {
        val trimmed = name.trim()
        return trimmed.length in 3..24
    }
}
