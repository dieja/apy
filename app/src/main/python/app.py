import os
import shutil
import zipfile
import requests

import sql

def check_version():
    result = sql.get_device_info()
    if result.get('code') != 0:
        return 1
    device_info = result.get("data")
    server_addr = device_info.get("server_addr")
    old_version = int(device_info.get("version"))
    try:
        res = requests.get(f'http://{server_addr}:9877/api/update').json()
        if res.get('code') != 0:
            return 2
        new_version = int(res.get("data").get("version"))
        print(new_version, old_version)
        if new_version > old_version:
            device_info["version"] = new_version
            sql.set_device_info(device_info)
            filepath = res.get("data").get("filepath")
            return filepath
        return 3
    except:
        return 4

def download_latest(workspace_path, filepath):
    result = sql.get_device_info()
    if result.get('code') != 0:
        return True
    server_addr = result.get("data").get("server_addr")
    res = requests.get(f'http://{server_addr}:9877/{filepath}')
    zip_file_path = os.path.join(workspace_path, filepath.split('/')[-1])
    with open(zip_file_path, 'wb') as f:
        f.write(res.content)
    return zip_file_path

def extract_zip(zip_file_path, extract_path):
    os.makedirs(extract_path, exist_ok=True)
    with zipfile.ZipFile(zip_file_path, 'r') as zip_ref:
        zip_ref.extractall(extract_path)
    return extract_path

def main():
    print('main')
    workspace_path = os.environ["HOME"]
    project_path = os.path.join(workspace_path, "python_project")
    res = check_version()
    print(res)
    if not isinstance(res, str):
        return
    zip_file_path = download_latest(workspace_path, res)
    shutil.rmtree(project_path)
    extract_zip(zip_file_path, project_path)
