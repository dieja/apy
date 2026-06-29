package cn.zb.apy

import android.app.Application
import android.view.accessibility.AccessibilityEvent
import cn.zb.apy.fast_accessibility.FastAccessibilityService
import kotlin.jvm.java

class MainApplication : Application() {
    companion object {
        private const val TAG = "MainApplication"
        lateinit var instance: Application
    }

    override fun onCreate() {
        super.onCreate()
        instance = this
        FastAccessibilityService.init(
            instance,
            MainAutoService::class.java,
            arrayListOf(
                AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED
            )
        )
    }
}
