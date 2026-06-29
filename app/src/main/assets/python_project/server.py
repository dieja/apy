
from flask import Flask, jsonify, redirect, request
from flask_cors import CORS
import os
import json
from datetime import datetime
from random import randint

import services
from config import config
from libs import actions

app = Flask(__name__)
CORS(app)


@app.get("/")
def index():
    return redirect("/static/index.html", code=302)

@app.get("/api/init")
def init():
    return jsonify(services.init(request.remote_addr))

@app.get("/api/info")
def info():
    return jsonify(services.info())

@app.post("/api/task/list")
def task_list():
    return jsonify(services.task_list(request.get_json()))

@app.get("/api/task/info/<int:task_id>")
def task_info(task_id):
    return jsonify(services.task_info(task_id))

@app.post("/api/task/create")
def create_task():
    return jsonify(services.create_task(request.get_json()))

@app.get("/api/task/stop/<int:task_id>")
def stop_task(task_id):
    return jsonify(services.stop_task(task_id))

@app.get("/api/task/retry/<int:task_id>")
def retry_task(task_id):
    return jsonify(services.retry_task(task_id))

@app.post("/api/upload")
def upload():
    try:
        filename = (str(int(datetime.now().timestamp())) + "_" + str(randint(1, 999999)) + "_" + request.files["file"].filename)
        request.files["file"].save(os.path.join(config.upload_path, filename))
        return jsonify({"code": 0, "status": "success", "msg": "上传成功!", "data": {"filename": filename}})
    except Exception as e:
        return jsonify({"code": 1, "status": "failed", "msg": "上传失败!", "data": {"error": str(e)}})

@app.get("/api/capture/<int:save_image>/<int:save_storage>")
def capture(save_image, save_storage):
    result = json.loads(main_activity.captureScreen(save_image == 1, save_storage == 2))
    if result["width"]:
        return jsonify({"code": 0, "status": "success", "msg": "截图成功!", "data": result})
    return jsonify({"code": 1, "status": "failed", "msg": "截图失败!", "data": result})



@app.route("/test/add/<int:a>/<int:b>")
def add(a, b):
    result = a + b
    return jsonify({"code": 0, "status": "success", "msg": "测试加法成功!", "data": result})

@app.route("/test/home")
def home():
    actions.home()
    return jsonify({"code": 0, "status": "success", "msg": "测试返回首页成功!", "data": 0})
