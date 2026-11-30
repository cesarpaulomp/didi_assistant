package com.unip.didi.app.wifi

import android.annotation.SuppressLint
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.net.wifi.WifiManager
import android.os.Handler
import android.os.Looper
import androidx.core.content.ContextCompat

class WifiScanner(context: Context) {
    private val appContext = context.applicationContext
    private val wifiManager = appContext.getSystemService(Context.WIFI_SERVICE) as WifiManager
    private val handler = Handler(Looper.getMainLooper())
    private var receiver: BroadcastReceiver? = null
    private var timeout: Runnable? = null

    @SuppressLint("MissingPermission")
    fun scan(onResult: (List<WifiNetwork>) -> Unit, onError: (String) -> Unit) {
        stop()
        if (!wifiManager.isWifiEnabled) {
            onError("Wi-Fi do smartphone desligado")
            return
        }

        val listener = object : BroadcastReceiver() {
            @Suppress("DEPRECATION")
            override fun onReceive(context: Context, intent: Intent) {
                val networks = wifiManager.scanResults.orEmpty().map {
                    WifiNetwork(ssid = it.SSID ?: "", rssi = it.level)
                }
                stop()
                onResult(networks)
            }
        }
        receiver = listener
        ContextCompat.registerReceiver(
            appContext,
            listener,
            IntentFilter(WifiManager.SCAN_RESULTS_AVAILABLE_ACTION),
            ContextCompat.RECEIVER_NOT_EXPORTED
        )

        val task = Runnable {
            stop()
            onError("Tempo esgotado ao buscar redes Wi-Fi")
        }
        timeout = task
        handler.postDelayed(task, TIMEOUT_MS)

        if (!wifiManager.startScan()) {
            stop()
            onError("Nao foi possivel buscar redes Wi-Fi agora")
        }
    }

    fun stop() {
        timeout?.let { handler.removeCallbacks(it) }
        timeout = null
        receiver?.let {
            try {
                appContext.unregisterReceiver(it)
            } catch (_: IllegalArgumentException) {
                // already unregistered
            }
        }
        receiver = null
    }

    companion object {
        private const val TIMEOUT_MS = 10_000L
    }
}
