package cn.zb.apy

import cn.zb.apy.fast_accessibility.FastAccessibilityService

class MainAutoService : FastAccessibilityService() {
    companion object {
        private const val TAG = "MainAutoService"
    }
    override val enableListenApp = true
}