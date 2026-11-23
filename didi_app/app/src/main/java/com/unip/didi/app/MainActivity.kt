package com.unip.didi.app

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import com.unip.didi.app.ui.navigation.DidiApp
import com.unip.didi.app.ui.theme.DidiAppTheme

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent {
            DidiAppTheme {
                DidiApp()
            }
        }
    }
}
