import json
import os
from datetime import datetime
from time import sleep
import requests

import sql
from config import config
from libs.device import Device
from libs.utils import extract_zip, Logger

"""
# 工作流
{
    'workflow': {
        'content': [
            {
                'step': 0,
                'action': 'start',
                'success_next': 3
            },
            {
                'step': 1,
                'action': 'click-image',
                'params': {
                    'image': '1.jpg',
                    'threshold': 0.8,
                    'duration': 200,
                    'index': 3
                },
                'success_next': 5,
                'fail_next': 5
            },
            {
                'step': 2,
                'action': 'click-point',
                'params': {
                    'x': 173,
                    'y': 872,
                    'duration': 200
                },
                'success_next': 5,
                'fail_next': 5
            },
            {
                'step': 3,
                'action': 'assert-color',
                'params': {
                    'pos': [265, 439],
                    'color': '#ffffff',
                    'offset': 5
                },
                'success_next': 5,
                'fail_next': 5
            },
            {
                'step': 4,
                'action': 'swipe-point',
                'params': {
                    'sx': 250,
                    'sy': 1600,
                    'ex': 800,
                    'ey': 1600,
                    'duration': 400
                },
                'success_next': 5,
                'fail_next': 5
            },
            {
                'step': 5,
                'action': 'end',
            }
        ],
        'file': res['data']['filename']
    }
}
"""

def notify_server(device_info, msg, file_path=None):
    server_addr = device_info.get('server_addr')
    if not server_addr:
        return False
    server_path = None
    try:
        if file_path:
            with open(file_path, 'rb') as f:
                res = requests.post(f'http://{server_addr}:9877/api/upload', files={'file': f}).json()
                if res.get('code') == 0:
                    server_path = res.get('data').get('filename')
        body = {
            'msg': msg
        }
        if server_path:
            body['server_path'] = server_path
        res = requests.post(f'http://{server_addr}:9877/api/notify', json=body).json()
        if res.get('code') != 0:
            return False
        return True
    except:
        return False


def workflow_loop():
    while True:
        sleep(5)
        tasks = sql.sqlite_execute(config.database.PATH, config.database.NAME, "SELECT * FROM tasks WHERE status = ? ORDER BY task_id ASC limit 1", (config.task_status.PENDING,))
        if tasks["data"]:
            task = tasks["data"][0]
            print("任务开始", task[0])
            workflow = json.loads(task[6])
            workflow["logger"] = Logger(name='apy', log_dir=os.path.join(config.log_path))
            workflow["logger"].info(f"{task[0]} 任务开始")
            init_workflow(workflow, task[0])
            run_workflow(workflow, task[0])
            clear_workflow(workflow, task[0])
            workflow["logger"].clear_logger()
            workflow["logger"] = None
        else:
            print("无等待中的任务")


def init_workflow(workflow, task_id):
    if workflow.get("file"):
        workflow["logger"].info(f"任务 {task_id} 存在附件, 开始解压")
        extract_path = extract_zip(os.path.join(config.upload_path, workflow["file"]))
        workflow["logger"].info(f"任务 {task_id} 附件解压完成")
        # file_path = os.path.join(extract_path, workflow["file"].split("_")[-1].split(".")[0])
        workflow["file_path"] = extract_path
        print(os.listdir(workflow["file_path"]))


def clear_workflow(workflow, task_id):
    print(f"任务 {task_id} 的日志文件: {workflow['logger'].log_file}")
    device_info = sql.get_device_info()["data"]
    # 压缩日志与图片 - 待完成
    notify_server(device_info, f'{task_id} upload', workflow['logger'].log_file)


run = True
stop = False
def run_workflow(workflow, task_id):
    device_info = sql.get_device_info()["data"]
    device_info["current_task_id"] = task_id
    device_info["status"] = config.task_status.RUNNING
    sql.set_device_info(device_info)
    sql.sqlite_execute(config.database.PATH, config.database.NAME, "UPDATE tasks SET status = ? WHERE task_id = ?", (config.task_status.RUNNING, task_id))
    workflow["logger"].info(f"任务 {task_id} 状态已保存, 正式开始执行")
    workflow_content = workflow["content"]
    workflow_file_path = workflow["file_path"]
    result_list = []
    result_status = config.task_status.STOPPED
    current_step = 0
    device = Device(config.workspace_path)
    global run, stop
    run = True
    stop = False
    notify_server(device_info, f'{task_id} start')
    while run:
        sleep(1)
        step = workflow_content[current_step]
        print(step)
        workflow["logger"].info(f"任务 {task_id} 开始下一步 {step}")
        if step["action"] == "start":
            result_list.append("start")
            current_step = step["success_next"]
        elif step["action"] == "end":
            result_list.append("end")
            break
        elif step["action"] == "swipe-point":
            res = device.swipe(step["params"]["sx"], step["params"]["sy"], step["params"]["ex"], step["params"]["ey"], step["params"]["duration"])
            if res:
                result_list.append((current_step, "swipe-point success"))
                current_step = step["success_next"]
            else:
                result_list.append((current_step, "swipe-point fail"))
                current_step = step["fail_next"]
        elif step["action"] == "click-point":
            res = device.click(step["params"]["x"], step["params"]["y"], step["params"]["duration"])
            if res:
                result_list.append((current_step, "click-point success"))
                current_step = step["success_next"]
            else:
                result_list.append((current_step, "click-point fail"))
                current_step = step["fail_next"]
        elif step["action"] == "click-image":
            res1 = device.find_screen_image(os.path.join(workflow_file_path, step["params"]["image"]))
            if len(res1) >= step["params"]["index"]:
                result_list.append((current_step, "findImage success"))
                res2 = device.click(res1[step["params"]["index"] - 1]["cx"], res1[step["params"]["index"] - 1]["cy"], step["params"]["duration"])
                if res2:
                    result_list.append((current_step, "click-image success"))
                    current_step = step["success_next"]
                else:
                    result_list.append((current_step, "click-image fail"))
                    current_step = step["fail_next"]
            else:
                result_list.append((current_step, "findImage fail"))
                current_step = step["fail_next"]
        elif step["action"] == "assert-color":
            res = device.assert_screen_color(step["params"]["color"], step["params"]["pos"], step["params"]["offset"])
            if res:
                result_list.append((current_step, "assert-color success"))
                current_step = step["success_next"]
            else:
                result_list.append((current_step, "assert-color fail"))
                current_step = step["fail_next"]
    stop = True
    if run == True:
        result_status = config.task_status.SUCCESS
        for result in result_list:
            if 'fail' in result:
                result_status = config.task_status.FAILURE
                break
    end_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    sql.sqlite_execute(config.database.PATH, config.database.NAME, "UPDATE tasks SET result_list = ?, status = ?, end_time = ?, update_time = ? WHERE task_id = ?", (json.dumps(result_list), result_status, end_time, end_time, task_id,))
    device_info = sql.get_device_info()["data"]
    device_info["current_task_id"] = 0
    device_info["status"] = config.task_status.STOPPED
    sql.set_device_info(device_info)
    notify_server(device_info, f'{task_id} end')
    workflow["logger"].info(f"任务 {task_id} 状态已保存, 任务结束")
    return result_list


def stop_workflow():
    global run, stop
    run = False
    index = 0
    while index < 10:
        index += 1
        sleep(1)
        if stop:
            break
    return stop
