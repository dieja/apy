package cn.zb.apy.fast_accessibility

import android.accessibilityservice.AccessibilityService
import android.accessibilityservice.GestureDescription
import android.graphics.Path
import android.graphics.Point
import android.os.Build
import android.util.Log
import androidx.annotation.RequiresApi
import kotlinx.coroutines.runBlocking


object FastAccessibilityApi {
    private const val TAG = "Action"

    /**
     * 无障碍服务是否可用
     * */
    @JvmStatic
    val isAccessibilityEnable get() = FastAccessibilityService.isServiceEnable

    /**
     * 请求无障碍服务
     * */
    @JvmStatic
    fun requireAccessibility() = FastAccessibilityService.requireAccessibility()

    /**
     * 全局操作快速调用
     * */
    @JvmStatic
    fun performAction(action: Int) = FastAccessibilityService.require.performGlobalAction(action)

    // 返回
    @JvmStatic
    fun back() = performAction(AccessibilityService.GLOBAL_ACTION_BACK)

    // Home键
    @JvmStatic
    fun home() = performAction(AccessibilityService.GLOBAL_ACTION_HOME)

    // 最近任务
    @JvmStatic
    fun recent() = performAction(AccessibilityService.GLOBAL_ACTION_RECENTS)

    // 电源菜单
    @JvmStatic
    fun powerDialog() = performAction(AccessibilityService.GLOBAL_ACTION_POWER_DIALOG)

    // 通知栏
    @JvmStatic
    fun notificationBar() = performAction(AccessibilityService.GLOBAL_ACTION_NOTIFICATIONS)

    // 通知栏 → 快捷设置
    @JvmStatic
    fun quickSettings() = performAction(AccessibilityService.GLOBAL_ACTION_QUICK_SETTINGS)

    // 应用分屏
    @JvmStatic
    fun splitScreen() = performAction(AccessibilityService.GLOBAL_ACTION_TOGGLE_SPLIT_SCREEN)

    // 锁屏
    @JvmStatic
    @RequiresApi(Build.VERSION_CODES.P)
    fun lockScreen() = performAction(AccessibilityService.GLOBAL_ACTION_LOCK_SCREEN)


    // 点击坐标点
    @JvmStatic
    fun click(x: Int, y: Int, duration: Long = 200L) {
        runBlocking {
            FastAccessibilityService.require.dispatchGesture(
                GestureDescription.Builder().apply {
                    addStroke(GestureDescription.StrokeDescription(Path().apply {
                        moveTo(x.toFloat(), y.toFloat())
                    }, 0L, duration))
                }.build(), object : AccessibilityService.GestureResultCallback() {
                    override fun onCompleted(gestureDescription: GestureDescription?) {
                        super.onCompleted(gestureDescription)
                        // 手势执行完成回调
                        Log.d(TAG, "onCompleted: (${x}, ${y}) 点击成功")
                    }
                }, null
            )
        }
    }

    // 从一个坐标点滑动到另一个坐标点
    @JvmStatic
    fun swipe(startX: Int, startY: Int, endX: Int, endY: Int, duration: Long = 1000L) {
        runBlocking {
            FastAccessibilityService.require.dispatchGesture(
                GestureDescription.Builder().apply {
                    addStroke(GestureDescription.StrokeDescription(Path().apply {
                        moveTo(startX.toFloat(), startY.toFloat())
                        lineTo(endX.toFloat(), endY.toFloat())
                    }, 0L, duration))
                }.build(), object : AccessibilityService.GestureResultCallback() {
                    override fun onCompleted(gestureDescription: GestureDescription?) {
                        super.onCompleted(gestureDescription)
                        // 手势执行完成回调
                        Log.d(TAG, "onCompleted: (${startX}, ${startY}) -> (${endX}, ${endY})滑动成功")
                    }
                }, null
            )
        }
    }

    // 根据点列表生成路径并滑动
    @JvmStatic
    fun swipeByPoints(points: List<Point>, duration: Long = 1000L) {
        if (points.isEmpty()) return
        runBlocking {
            FastAccessibilityService.require.dispatchGesture(
                GestureDescription.Builder().apply {
                    addStroke(GestureDescription.StrokeDescription(Path().apply {
                        points.forEachIndexed { index, point ->
                            if (index == 0) {
                                moveTo(point.x.toFloat(), point.y.toFloat())
                            } else {
                                lineTo(point.x.toFloat(), point.y.toFloat())
                            }
                        }
                    }, 0L, duration))
                }.build(), object : AccessibilityService.GestureResultCallback() {
                    override fun onCompleted(gestureDescription: GestureDescription?) {
                        super.onCompleted(gestureDescription)
                        // 手势执行完成回调
                        Log.d(TAG, "onCompleted: 滑动成功")
                    }
                }, null
            )
        }
    }
}
