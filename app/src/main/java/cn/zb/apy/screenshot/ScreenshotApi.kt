package cn.zb.apy.screenshot

import android.app.Activity
import android.content.Context
import android.content.Intent
import android.graphics.Bitmap
import android.graphics.PixelFormat
import android.graphics.Point
import android.hardware.display.DisplayManager
import android.media.ImageReader
import android.media.projection.MediaProjection
import android.media.projection.MediaProjectionManager
import android.media.projection.MediaProjection.Callback
import android.os.Build
import android.os.Environment
import android.os.Handler
import android.os.Looper
import android.provider.MediaStore
import android.util.Log
import androidx.core.graphics.createBitmap
import java.io.File
import java.io.FileOutputStream
import java.io.OutputStream


class ScreenshotApi(private val activity: Activity) {
    private val TAG = "Screenshot"

    private val REQUEST_CODE = 1001
    private var mediaProjection: MediaProjection? = null
    private var imageReader: ImageReader? = null
    private var screenWidth = 0
    private var screenHeight = 0

    val isServiceEnable: Boolean get() = imageReader != null   // 截图服务是否可用

    // 请求截图 → 先启动服务
    fun requestCapture() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            val intent = Intent(activity, ScreenshotService::class.java)
            activity.startForegroundService(intent)
        }

        val mgr = activity.getSystemService(Context.MEDIA_PROJECTION_SERVICE) as MediaProjectionManager
        activity.startActivityForResult(mgr.createScreenCaptureIntent(), REQUEST_CODE)
    }

    private val mediaProjectionCallback = object : Callback() {

    }
    // 授权返回
    fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        if (requestCode == REQUEST_CODE && resultCode == Activity.RESULT_OK && data != null) {
            val mgr = activity.getSystemService(Context.MEDIA_PROJECTION_SERVICE) as MediaProjectionManager
            mediaProjection = mgr.getMediaProjection(resultCode, data)

            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
                mediaProjection?.registerCallback(mediaProjectionCallback, Handler(Looper.getMainLooper()))
            }

            val point = Point()
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
                val metrics = activity.windowManager.currentWindowMetrics
                val bounds = metrics.bounds
                point.set(bounds.width(), bounds.height())
            } else {
                @Suppress("DEPRECATION")
                activity.windowManager.defaultDisplay.getRealSize(point)
            }
            screenWidth = point.x
            screenHeight = point.y

            Log.d(TAG, "onActivityResult: (${screenWidth}, ${screenHeight})")

            imageReader = ImageReader.newInstance(screenWidth, screenHeight, PixelFormat.RGBA_8888, 1)
            mediaProjection?.createVirtualDisplay(
                "capture",
                screenWidth, screenHeight,
                activity.resources.displayMetrics.densityDpi,
                DisplayManager.VIRTUAL_DISPLAY_FLAG_AUTO_MIRROR,
                imageReader!!.surface, null, null
            )
        }
    }

    // 截图
    fun capture(saveImage: Boolean, saveImagePath: String, getBitmap: Boolean) : Any {
        val image = imageReader?.acquireNextImage()
        if (image == null || !saveImage) {
            image?.close()
            return "{\"filePath\": \"\", \"width\": ${screenWidth}, \"height\": ${screenHeight}}"
        }
        val plane = image.planes[0]
        val buffer = plane.buffer
        val pixelStride = plane.pixelStride
        val rowStride = plane.rowStride
        val rowPadding = rowStride - pixelStride * image.width
        val bitmap = createBitmap(image.width + rowPadding / pixelStride, image.height)
        bitmap.copyPixelsFromBuffer(buffer)
        val finalBitmap = Bitmap.createBitmap(bitmap, 0, 0, image.width, image.height)
        bitmap.recycle()
        image.close()
        if (getBitmap) {
            return finalBitmap
        }
        return "{\"filePath\": \"${save(finalBitmap, saveImagePath)}\", \"width\": ${screenWidth}, \"height\": ${screenHeight}}"
    }

    // 保存
    private fun save(finalBitmap: Bitmap, saveImagePath: String) : String {
        val fileName = "screen_${System.currentTimeMillis()}.jpg"
        var filePath = ""
        val out: OutputStream?
        if (saveImagePath.isNotEmpty()) {
            val file = File(saveImagePath, fileName)
            out = FileOutputStream(file)
            filePath = file.absolutePath
        } else if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            val values = android.content.ContentValues()
            values.put(MediaStore.Images.Media.MIME_TYPE, "image/jpeg")
            values.put(MediaStore.Images.Media.RELATIVE_PATH, "Pictures/Screenshots")
            values.put(MediaStore.Images.Media.DISPLAY_NAME, fileName)
            val uri = activity.contentResolver.insert(MediaStore.Images.Media.EXTERNAL_CONTENT_URI, values)
            out = activity.contentResolver.openOutputStream(uri!!)
            filePath = "/storage/emulated/0/Pictures/Screenshots/${fileName}"
        } else {
            val dir = File(Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_PICTURES), "Screenshots")
            if (!dir.exists()) dir.mkdirs()
            val file = File(dir, fileName)
            out = FileOutputStream(file)
            filePath = file.absolutePath
        }
        out?.use { finalBitmap.compress(Bitmap.CompressFormat.JPEG, 95, it) }
        finalBitmap.recycle()
        return filePath
    }

    private fun release() {
//        mediaProjection?.stop()
//        imageReader?.close()
//        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
//            activity.stopService(Intent(activity, ScreenshotService::class.java))
//        }
    }
}