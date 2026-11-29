package com.unip.didi.app.ui.screens.settings

object AgentCatalogProvider {
    private const val SUPPORTED_MAJOR = 1
    private val VERSION_PATTERN = Regex("""\d+\.\d+""")

    private val LANGUAGES_V1 = listOf(
        LanguageOptionDto("pt-BR", "Português (Brasil)"),
        LanguageOptionDto("en-US", "English (US)"),
        LanguageOptionDto("es-ES", "Español")
    )

    private val VOICES_V1 = listOf(
        VoiceOptionDto("pt-BR-Wavenet-A", "Voz Feminina Padrão"),
        VoiceOptionDto("pt-BR-Wavenet-B", "Voz Masculina Padrão"),
        VoiceOptionDto("pt-BR-Neural2-A", "Neural Natural Feminina"),
        VoiceOptionDto("en-US-Wavenet-D", "English US Male"),
        VoiceOptionDto("en-US-Neural2-F", "English US Female")
    )

    fun isCompatible(version: String): Boolean {
        if (!VERSION_PATTERN.matches(version)) return false
        return version.substringBefore('.').toIntOrNull() == SUPPORTED_MAJOR
    }

    fun languages(version: String): List<LanguageOptionDto> =
        if (isCompatible(version)) LANGUAGES_V1 else emptyList()

    fun voices(version: String): List<VoiceOptionDto> =
        if (isCompatible(version)) VOICES_V1 else emptyList()
}
