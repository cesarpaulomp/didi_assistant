package com.unip.didi.app.wifi

import android.content.Context
import android.content.Intent
import android.net.wifi.WifiManager
import android.os.Looper
import androidx.test.core.app.ApplicationProvider
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.Shadows.shadowOf
import org.robolectric.annotation.Config
import java.util.concurrent.TimeUnit

@RunWith(RobolectricTestRunner::class)
@Config(sdk = [34])
class WifiScannerTest {
    @Suppress("DEPRECATION")
    private fun setWifi(enabled: Boolean) {
        wifiManager.setWifiEnabled(enabled)
    }

    private val context: Context = ApplicationProvider.getApplicationContext()
    private val wifiManager = context.getSystemService(Context.WIFI_SERVICE) as WifiManager

    @Test
    fun wifiOffReportsError() {
        setWifi(false)
        val errors = mutableListOf<String>()
        WifiScanner(context).scan(onResult = {}, onError = { errors.add(it) })
        assertEquals(listOf("Wi-Fi do smartphone desligado"), errors)
    }

    @Test
    fun scanResultsBroadcastDeliversNetworks() {
        setWifi(true)
        val results = mutableListOf<List<WifiNetwork>>()
        val scanner = WifiScanner(context)
        scanner.scan(onResult = { results.add(it) }, onError = { error("unexpected: $it") })

        context.sendBroadcast(Intent(WifiManager.SCAN_RESULTS_AVAILABLE_ACTION))
        shadowOf(Looper.getMainLooper()).idle()

        assertEquals(1, results.size)
        scanner.stop()
    }

    @Test
    fun timeoutReportsErrorWhenNoBroadcastArrives() {
        setWifi(true)
        val errors = mutableListOf<String>()
        val scanner = WifiScanner(context)
        scanner.scan(onResult = { error("unexpected result") }, onError = { errors.add(it) })

        shadowOf(Looper.getMainLooper()).idleFor(11, TimeUnit.SECONDS)

        assertEquals(listOf("Tempo esgotado ao buscar redes Wi-Fi"), errors)
        scanner.stop()
    }

    @Test
    fun stopCancelsPendingTimeout() {
        setWifi(true)
        val errors = mutableListOf<String>()
        val scanner = WifiScanner(context)
        scanner.scan(onResult = {}, onError = { errors.add(it) })
        scanner.stop()

        shadowOf(Looper.getMainLooper()).idleFor(11, TimeUnit.SECONDS)

        assertTrue(errors.isEmpty())
    }
}

