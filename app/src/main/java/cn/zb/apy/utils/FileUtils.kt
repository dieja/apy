package cn.zb.apy.utils

import android.content.Context
import android.util.Log
import java.io.File
import java.io.InputStream
import kotlin.reflect.typeOf

object FileUtils {
    val TAG = "FileUtils"

    fun copyFileToFile(
        context: Context,
        sourceFilePath: String,
        destFilePath: String,
    ) {
        val isAsset = !sourceFilePath.startsWith("/")
        val destFile = File(destFilePath)
        try {
            val inputStream: InputStream = if (isAsset) {
                context.assets.open(sourceFilePath)
            } else {
                File(sourceFilePath).inputStream()
            }
            inputStream.use { input ->
                destFile.outputStream().use { output ->
                    input.copyTo(output)
                }
            }
        } catch (e: Exception) {
            Log.e(TAG, "copyFileToFile: 复制失败! ${e.message}")
        }
    }

    fun copyFileToFolder(
        context: Context,
        sourceFilePath: String,
        destFolderPath: String,
    ) {
        val isAsset = !sourceFilePath.startsWith("/")
        val destDir = File(destFolderPath)
        if (!destDir.exists()) destDir.mkdirs()
        try {
            val sourceFileName: String = if (isAsset) {
                sourceFilePath.split("/").last()
            } else {
                File(sourceFilePath).name
            }
            copyFileToFile(context, sourceFilePath, "$destFolderPath/$sourceFileName")
        } catch (e: Exception) {
            Log.e(TAG, "copyFileToFolder: 复制失败! ${e.message}")
        }
    }

    fun copyFolderToFolder(
        context: Context,
        sourceFolderPath: String,
        destFolderPath: String,
    ) {
        val isAsset = !sourceFolderPath.startsWith("/")
        val destDir = File(destFolderPath)
        if (!destDir.exists()) destDir.mkdirs()
        try {
            val fileNames: Array<String>? = if (isAsset) {
                context.assets.list(sourceFolderPath)
            } else {
                File(sourceFolderPath).list()
            }
            if (fileNames != null && fileNames.isNotEmpty()) {
                for (fileName in fileNames) {
                    val nextSourcePath = if (sourceFolderPath.isEmpty()) fileName else "$sourceFolderPath/$fileName"
                    val nextDestPath = "$destFolderPath/$fileName"
                    if (isAsset) {
                        val children = context.assets.list(nextSourcePath)
                        if (!children.isNullOrEmpty()) {
                            copyFolderToFolder(context, nextSourcePath, nextDestPath)
                        } else {
                            copyFileToFile(context, nextSourcePath, nextDestPath)
                        }
                    } else {
                        val sourceFile = File(nextSourcePath)
                        if (sourceFile.isDirectory) {
                            copyFolderToFolder(context, nextSourcePath, nextDestPath)
                        } else {
                            copyFileToFile(context, nextSourcePath, nextDestPath)
                        }
                    }
                }
            }
        } catch (e: Exception) {
            Log.e(TAG, "copyFolderToFolder: 复制失败! ${e.message}")
        }
    }
}