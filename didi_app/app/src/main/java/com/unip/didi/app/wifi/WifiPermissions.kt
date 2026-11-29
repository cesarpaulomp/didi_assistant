package com.unip.didi.app.wifi

object WifiPermissions {
    private const val NEARBY_WIFI_DEVICES = "android.permission.NEARBY_WIFI_DEVICES"
    private const val ACCESS_FINE_LOCATION = "android.permission.ACCESS_FINE_LOCATION"
    private const val ANDROID_13_API = 33

    fun requiredPermission(sdkInt: Int): String {
        return if (sdkInt >= ANDROID_13_API) NEARBY_WIFI_DEVICES else ACCESS_FINE_LOCATION
    }
}
