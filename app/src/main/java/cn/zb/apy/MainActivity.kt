package cn.zb.apy

import android.content.Intent
import android.os.Bundle
import android.util.Log
import androidx.appcompat.app.AppCompatActivity
import cn.zb.apy.databinding.ActivityMainBinding
import cn.zb.apy.fast_accessibility.FastAccessibilityService
import cn.zb.apy.screenshot.ScreenshotApi
import cn.zb.apy.utils.AppUtils.launch
import cn.zb.apy.utils.FileUtils.copyFolderToFolder
import com.chaquo.python.Kwarg
import com.chaquo.python.Python
import com.chaquo.python.android.AndroidPlatform
import java.io.File
import java.net.ServerSocket


class MainActivity : AppCompatActivity() {
    val TAG = "MainActivity"
    private lateinit var binding: ActivityMainBinding
    private lateinit var screenshotApi: ScreenshotApi
    private var PythonFlag = false
    private var ServerFlag = false
    private var AutoServiceFlag = false
    private var ScreenshotFlag = false

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityMainBinding.inflate(layoutInflater)
        setContentView(binding.root)
        binding.sampleText.text = stringFromJNI()
        binding.sampleText.setOnClickListener {
            binding.sampleText.text = "文本被点击了！"
            Log.d(TAG, "sampleText 被点击了")
            launchApp("bin.mt.plus")
        }

        supportActionBar?.hide()

        screenshotApi = ScreenshotApi(this)
        initProject()
        initPython()
        initServer()
        binding.acb.setOnClickListener {
            initAutoService()
        }
        binding.scb.setOnClickListener {
            initScreenshotService()
        }
    }

    fun captureScreen(saveImage: Boolean, saveStorage: Boolean) : Any {
        if (!screenshotApi.isServiceEnable) {
            initScreenshotService()
            return "{\"filePath\": \"\", \"width\": 0, \"height\": 0}"
        }
        if (saveStorage) {
            return screenshotApi.capture(saveImage, filesDir.absolutePath, false)
        }
        return screenshotApi.capture(saveImage, "", false)
    }

    fun launchApp(packageName: String) {
        launch(this, packageName)
    }

    fun initProject() {
        val pythonProjectDir = File(filesDir, "python_project")
        val localVersionFile = File(pythonProjectDir, "version.txt")
        val assetsVersion = try {
            assets.open("python_project/version.txt").bufferedReader().use { it.readText().trim().toInt() }
        } catch (e: Exception) {
            0
        }
        val localVersion = if (localVersionFile.exists()) {
            localVersionFile.readText().trim().toInt()
        } else {
            0
        }
        if (localVersion < assetsVersion || !pythonProjectDir.exists() || pythonProjectDir.listFiles().isNullOrEmpty()) {
            Log.d("AppStartup", "检测到版本更新 ($localVersion -> $assetsVersion)，开始覆盖复制业务代码...")
            if (pythonProjectDir.exists()) pythonProjectDir.deleteRecursively()
            copyFolderToFolder(this, "python_project", pythonProjectDir.absolutePath)
        } else {
            Log.d("AppStartup", "业务代码已是最新版本 ($localVersion)，跳过复制。")
        }
    }

    fun initPython() {
        if (!Python.isStarted()) {
            Python.start(AndroidPlatform(this))
            Log.d("Python", "Python环境初始化成功！")
            PythonFlag = true
        }
    }

    fun initServer() {
        fun isPortOccupied(port: Int): Boolean {
            return try {
                val socket = ServerSocket(port)
                socket.close()
                false
            } catch (e: Exception) {
                true
            }
        }
        val python = Python.getInstance()
        val pythonProjectDir = File(filesDir, "python_project").absolutePath
        python.getModule("sys").get("path")?.callAttr("insert", 0, pythonProjectDir)
        val app = python.getModule("app")
        app.callAttr("main")
        val server = python.getModule("server")
        val host = "0.0.0.0"
        val port = 9876
        try {
            Thread {
                server.put("main_activity", this)
                server.get("app")?.callAttr("run", host, port, Kwarg("debug", false), Kwarg("use_reloader", false))
            }.start()
            Thread {
                var index = 0
                while (index < 100 && !isPortOccupied(port)) {
                    index++
                    Thread.sleep(618)
                }
                Log.d("Server", "服务器启动成功！访问地址：http://127.0.0.1:${port}")
                runOnUiThread {
                    ServerFlag = true
                    binding.fcb.isChecked = ServerFlag
                }
            }.start()
        } catch (e: Exception) {
            Log.d("Server", "服务器启动失败！${e.message}")
        }

    }

    fun initAutoService() {
        if (!FastAccessibilityService.isServiceEnable) {
            FastAccessibilityService.requireAccessibility()
            Thread {
                var index = 0
                while (index < 100 && !FastAccessibilityService.isServiceEnable) {
                    index++
                    Thread.sleep(618)
                }
                Log.d("AutoService", "无障碍权限获取成功！")
                runOnUiThread {
                    binding.acb.isEnabled = false
                    AutoServiceFlag = true
                    binding.acb.isChecked = AutoServiceFlag
                }
            }.start()
        }
    }

    fun initScreenshotService() {
        if (!screenshotApi.isServiceEnable) {
            screenshotApi.requestCapture()
            Thread {
                var index = 0
                while (index < 100 && !screenshotApi.isServiceEnable) {
                    index++
                    Thread.sleep(618)
                }
                Log.d("ScreenshotService", "截图权限获取成功！")
                runOnUiThread {
                    binding.scb.isEnabled = false
                    ScreenshotFlag = true
                    binding.scb.isChecked = ScreenshotFlag
                }
            }.start()
        }
    }

    override fun onResume() {
        super.onResume()
        binding.pcb.isChecked = PythonFlag
        binding.fcb.isChecked = ServerFlag
        binding.acb.isChecked = AutoServiceFlag
        binding.scb.isChecked = ScreenshotFlag
    }

    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        super.onActivityResult(requestCode, resultCode, data)
        screenshotApi.onActivityResult(requestCode, resultCode, data)
    }

    external fun stringFromJNI(): String
    companion object {
        // Used to load the 'fpy' library on application startup.
        init {
            System.loadLibrary("apy")
        }
    }
}
