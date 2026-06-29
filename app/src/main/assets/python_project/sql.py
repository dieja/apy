import json
import os
import sqlite3

from config import config


def sqlite_execute(db_path, db_name, sql, params=()):
    with sqlite3.connect(os.path.join(db_path, db_name)) as conn:
        cursor = conn.cursor()
        if params:
            cursor.execute(sql, params)
        else:
            cursor.execute(sql)
        new_id = cursor.lastrowid
        conn.commit()
        return {'data': cursor.fetchall(), 'desc': cursor.description, 'new_id': new_id}

def get_device_info():
    if os.path.exists(f"{config.workspace_path}/device.json"):
        with open(f"{config.workspace_path}/device.json", "r") as f:
            device_info = json.load(f)
            if device_info.get("initialized"):
                return {"code": 0, "msg": "获取设备信息成功!", "data": {"initialized": device_info["initialized"], "server_addr": device_info["server_addr"], "version": device_info["version"], "did": device_info["did"], "width": device_info["width"], "height": device_info["height"], "status": device_info["status"], "task_id": device_info["task_id"], "current_task_id": device_info["current_task_id"]}}
    return {"code": 1, "msg": "设备未初始化!", "data": {"initialized": False, "server_addr": "", "version": 0, "did": 0, "width": 0, "height": 0, "status": config.task_status.STOPPED, "task_id": 0, "current_task_id": 0}}

def set_device_info(info):
    with open(f"{config.workspace_path}/device.json", "w") as f:
        f.write(json.dumps(info))
