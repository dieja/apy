from threading import Thread
from time import sleep

import solve
import sql
from workflow import workflow_loop


def check_init():
    return sql.get_device_info().get("code") == 0

def init(server_addr):
    result = sql.get_device_info()
    if result.get("code") == 0:
        return {"code": 0, "status": "success", "msg": "设备已初始化!", "data": result["data"]}
    result = solve.init(server_addr)
    if result.get("code") == 0:
        sql.set_device_info(result["data"])
        return {"code": 0, "status": "success", "msg": result["msg"], "data": result["data"]}
    return {"code": 1, "status": "failed", "msg": result["msg"], "data": result["data"]}

def info():
    result = sql.get_device_info()
    if result.get("code") == 0:
        return {"code": 0, "status": "success", "msg": result["msg"], "data": result["data"]}
    return {"code": 1, "status": "failed", "msg": result["msg"], "data": result["data"]}

def task_list(data):
    if not check_init():
        return {"code": 1, "status": "failed", "msg": "设备未初始化!", "data": None}
    page_no = data.get("page_no", 1)
    page_size = data.get("page_size", 10)
    result = solve.task_list(page_no, page_size)
    if result.get("code") == 0:
        return {"code": 0, "status": "success", "msg": result["msg"], "data": result["data"]}
    return {"code": 1, "status": "failed", "msg": result["msg"], "data": result["data"]}

def task_info(task_id):
    if not check_init():
        return {"code": 1, "status": "failed", "msg": "设备未初始化!", "data": None}
    result = solve.task_info(task_id)
    if result.get("code") == 0:
        return {"code": 0, "status": "success", "msg": result["msg"], "data": result["data"]}
    return {"code": 1, "status": "failed", "msg": result["msg"], "data": result["data"]}

def create_task(data):
    if not check_init():
        return {"code": 1, "status": "failed", "msg": "设备未初始化!", "data": None}
    if not data.get("workflow"):
        return {"code": 1, "status": "failed", "msg": "workflow 未传递!", "data": None}
    task_id = data.get("task_id")
    if not task_id:
        task_id = sql.get_device_info()["data"]["task_id"]
    result = solve.create_task(workflow=data["workflow"], task_id=task_id)
    if result.get("code") == 0:
        return {"code": 0, "status": "success", "msg": result["msg"], "data": result["data"]}
    return {"code": 1, "status": "failed", "msg": result["msg"], "data": result["data"]}

def stop_task(task_id):
    if not check_init():
        return {"code": 1, "status": "failed", "msg": "设备未初始化!", "data": None}
    result = solve.stop_task(task_id)
    if result.get("code") == 0:
        return {"code": 0, "status": "success", "msg": result["msg"], "data": result["data"]}
    return {"code": 1, "status": "failed", "msg": result["msg"], "data": result["data"]}

def retry_task(task_id):
    if not check_init():
        return {"code": 1, "status": "failed", "msg": "设备未初始化!", "data": None}
    result = solve.retry_task(task_id)
    if result.get("code") == 0:
        return {"code": 0, "status": "success", "msg": result["msg"], "data": result["data"]}
    return {"code": 1, "status": "failed", "msg": result["msg"], "data": result["data"]}


def start_workflow_loop():
    while not check_init():
        sleep(5)
    workflow_loop()

def watch_workflow_loop():
    thread = None
    while True:
        if not thread or not thread.is_alive():
            thread = Thread(target=start_workflow_loop)
            thread.start()
        sleep(5)

Thread(target=watch_workflow_loop).start()
