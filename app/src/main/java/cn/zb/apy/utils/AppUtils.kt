package cn.zb.apy.utils

import android.content.ActivityNotFoundException
import android.content.Context
import android.content.Intent
import android.util.Log

object AppUtils {
    val TAG = "AppUtils"
    @JvmStatic
    fun launch(context: Context, packageName: String) {
        try {
            val intent = context.packageManager.getLaunchIntentForPackage(packageName)
            if (intent != null) {
                intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                context.startActivity(intent)
            }
        } catch (e: ActivityNotFoundException) {
            Log.e(TAG, "launchApp: 启动失败! ${e.message}")
        }
    }
}