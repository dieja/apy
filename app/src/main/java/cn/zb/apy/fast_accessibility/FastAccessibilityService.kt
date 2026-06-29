package cn.zb.apy.fast_accessibility

import android.accessibilityservice.AccessibilityService
import android.content.Context
import android.view.accessibility.AccessibilityEvent
import android.content.ComponentName
import android.content.Intent
import android.os.Bundle
import android.provider.Settings
import android.util.Log


abstract class FastAccessibilityService : AccessibilityService() {
    companion object {
        private const val TAG = "FastAccessibilityService"
        var instance: FastAccessibilityService? = null  // 无障碍服务对象实例，暴露给外部调用
        val isServiceEnable: Boolean get() = instance != null   // 无障碍服务是否可用
        private var _appContext: Context? = null    // 幕后属性，对外表现为只读，对内表现为可读写
        val appContext get() = _appContext ?: throw NullPointerException("需要在Application的onCreate()中调用init()")
        lateinit var specificServiceClass: Class<*> // 具体无障碍服务实现类的类类型
        private var listenEventTypeList = arrayListOf(AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED) // 监听的event类型列表

        /**
         * 库初始化方法，必须在Application的OnCreate()中调用
         *
         * @param context Context上下文
         * @param clazz 无障碍服务的类类型
         * @param typeList 监听的事件类型列表，不传默认只监听TYPE_WINDOW_STATE_CHANGED类型
         * */
        fun init(context: Context, clazz: Class<*>, typeList: ArrayList<Int>? = null) {
            _appContext = context.applicationContext
            specificServiceClass = clazz
            typeList?.let { listenEventTypeList = it }
        }

        /**
         * 请求无障碍服务权限，即跳转无障碍设置页
         * */
        fun requireAccessibility(
            cls: Class<*> = specificServiceClass,
            ctx: Context = appContext
        ) {
            if (!isServiceEnable) {
                ctx.startActivity(Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS).apply {
                    addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                    val cs = ComponentName(appContext.packageName, cls.name).flattenToString()
                    putExtra(":settings:fragment_args_key", cs)
                    putExtra(":settings:show_fragment_args", Bundle().apply { putString(":settings:fragment_args_key", cs) })
                })
            }
        }

        /**
         * 无障碍服务Action套一层，没权限直接跳设置
         * */
        val require get() = run { requireAccessibility(); instance!! }
    }

    abstract val enableListenApp: Boolean   // 是否监听APP的标记，不重写默认不监听

    override fun onAccessibilityEvent(event: AccessibilityEvent?) {
        if (!enableListenApp || event == null) return
        if (event.eventType in listenEventTypeList) {
            val className = event.className
            val packageName = event.packageName
            val eventType = event.eventType
            Log.d(TAG, "onAccessibilityEvent: ${className}-${packageName}-${eventType}")
        }
    }
    
    override fun onServiceConnected() {
        if (this::class.java == specificServiceClass){
            instance = this
            Log.d(TAG, "onServiceConnected: 服务已连接")
        }
    }

    override fun onDestroy() {
        super.onDestroy()
        if (this::class.java == specificServiceClass) instance = null
    }

    override fun onInterrupt() {}
}