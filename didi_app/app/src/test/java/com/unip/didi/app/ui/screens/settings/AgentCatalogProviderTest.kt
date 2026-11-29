package com.unip.didi.app.ui.screens.settings

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class AgentCatalogProviderTest {
    @Test
    fun version1IsCompatibleAndHasCatalog() {
        assertTrue(AgentCatalogProvider.isCompatible("1.0"))
        assertTrue(AgentCatalogProvider.isCompatible("1.7"))
        assertEquals(3, AgentCatalogProvider.languages("1.0").size)
        assertEquals(5, AgentCatalogProvider.voices("1.0").size)
        assertEquals("pt-BR", AgentCatalogProvider.languages("1.0").first().code)
        assertEquals("pt-BR-Wavenet-A", AgentCatalogProvider.voices("1.0").first().id)
    }

    @Test
    fun incompatibleMajorHasNoCatalog() {
        assertFalse(AgentCatalogProvider.isCompatible("2.0"))
        assertTrue(AgentCatalogProvider.languages("2.0").isEmpty())
        assertTrue(AgentCatalogProvider.voices("2.0").isEmpty())
    }

    @Test
    fun malformedVersionIsIncompatible() {
        assertFalse(AgentCatalogProvider.isCompatible(""))
        assertFalse(AgentCatalogProvider.isCompatible("1"))
        assertFalse(AgentCatalogProvider.isCompatible("v1.0"))
        assertFalse(AgentCatalogProvider.isCompatible("1.0.0"))
        assertFalse(AgentCatalogProvider.isCompatible("99999999999999999999.0"))
    }
}
