import hashlib
import json
import math
import os
from datetime import datetime
from random import randint

import sql
from config import config
from libs.utils import captureScreen
from workflow import stop_workflow


def init(server_addr):
    sql.set_device_info({"initialized": False, "server_addr": "", "version": 0, "did": 0, "width": 0, "height": 0, "status": config.task_status.STOPPED, "task_id": 0, "current_task_id": 0})
    os.makedirs(config.log_path, exist_ok=True)
    os.makedirs(config.upload_path, exist_ok=True)
    os.makedirs(config.database.PATH, exist_ok=True)
    sql.sqlite_execute(config.database.PATH, config.database.NAME,"CREATE TABLE IF NOT EXISTS tasks (task_id INTEGER PRIMARY KEY, status TEXT, create_time TEXT, start_time TEXT, end_time TEXT, update_time TEXT, workflow TEXT, result_list TEXT, log TEXT)")
    did = hashlib.md5(str(datetime.now().timestamp() + randint(0, 1000000) + randint(0, 1000000)).encode()).hexdigest()
    result = captureScreen(0)
    if result["width"]:
        return {"code": 0, "msg": "初始化成功!", "data": {"initialized": True, "server_addr": server_addr, "version": 1, "did": did, "width": result["width"], "height": result["height"], "status": config.task_status.STOPPED, "task_id": 1, "current_task_id": 0}}
    return {"code": 1, "msg": "初始化失败!", "data": {"initialized": False, "server_addr": "", "version": 0, "did": 0, "width": 0, "height": 0, "status": config.task_status.STOPPED, "task_id": 0, "current_task_id": 0}}

def task_list(page_no, page_size):
    offset = (page_no - 1) * page_size
    tasks1 = sql.sqlite_execute(config.database.PATH, config.database.NAME, "SELECT * FROM tasks ORDER BY task_id DESC LIMIT ?, ?", (offset, page_size))
    if tasks1["data"]:
        tasks2 = []
        table_head = [col[0] for col in tasks1["desc"]]
        table_head_len = len(table_head)
        for task in tasks1["data"]:
            index = 0
            task_detail = {}
            while index < table_head_len:
                task_detail[table_head[index]] = task[index]
                index += 1
            tasks2.append(task_detail)
        total_page = math.ceil(sql.get_device_info()["data"].get("task_id", 0) / page_size)
        return {"code": 0, "msg": "获取任务列表成功!", "data": {"list": tasks2, "total_page": total_page}}
    return {"code": 1, "msg": "获取任务列表失败!", "data": {"list": [], "total_page": 0}}

def task_info(task_id):
    tasks1 = sql.sqlite_execute(config.database.PATH, config.database.NAME, "SELECT * FROM tasks WHERE task_id = ?", (task_id,))
    if tasks1["data"]:
        task = tasks1["data"][0]
        table_head = [col[0] for col in tasks1["desc"]]
        table_head_len = len(table_head)
        index = 0
        task_detail = {}
        while index < table_head_len:
            task_detail[table_head[index]] = task[index]
            index += 1
        return {"code": 0, "msg": "获取任务信息成功!", "data": {"list": [task_detail], "total_page": 1}}
    return {"code": 1, "msg": "任务不存在!", "data": {"list": [], "total_page": 0}}

def create_task(workflow, task_id):
    workflow_content = json.dumps(workflow)
    start_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        sql.sqlite_execute(config.database.PATH, config.database.NAME, "INSERT INTO tasks (task_id, status, start_time, update_time, workflow) VALUES (?, ?, ?, ?, ?)", (task_id, config.task_status.PENDING, start_time, start_time, workflow_content))
        device_info = sql.get_device_info()["data"]
        device_info["task_id"] = task_id + 1
        sql.set_device_info(device_info)
        return {"code": 0, "msg": "创建任务成功!", "data": {"task_id": task_id}}
    except:
        return {"code": 1, "msg": "创建任务失败!", "data": {"task_id": 0}}

def stop_task(task_id):
    if task_id != sql.get_device_info()["data"]["current_task_id"]:
        tasks = sql.sqlite_execute(config.database.PATH, config.database.NAME, "SELECT count(*) FROM tasks WHERE task_id = ?", (task_id,))
        if tasks["data"][0][0] == 0:
            return {"code": 1, "msg": "任务不存在!", "data": {"task_id": 0}}
        sql.sqlite_execute(config.database.PATH, config.database.NAME, "UPDATE tasks SET status = ? WHERE task_id = ?", (config.task_status.STOPPED, task_id))
        return {"code": 0, "msg": "停止当前任务成功!", "data": {"task_id": task_id}}
    status = stop_workflow()
    if status:
        return {"code": 0, "msg": "停止当前任务成功!", "data": {"task_id": task_id}}
    return {"code": 1, "msg": "停止当前任务失败!", "data": {"task_id": 0}}

def retry_task(task_id):
    tasks = sql.sqlite_execute(config.database.PATH, config.database.NAME, "SELECT * FROM tasks WHERE task_id = ?", (task_id,))
    if tasks["data"]:
        update_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        sql.sqlite_execute(config.database.PATH, config.database.NAME, "UPDATE tasks SET update_time = ?, status = ? WHERE task_id = ?", (update_time, config.task_status.PENDING, task_id))
        return {"code": 0, "msg": "重试任务成功!", "data": {"task_id": task_id}}
    return {"code": 1, "msg": "任务不存在!", "data": {"task_id": 0}}
