import os
from libs.utils import Constants


config = Constants()

config.task_status = Constants()
config.task_status.RUNNING = "running"
config.task_status.PENDING = "pending"
config.task_status.STOPPED = "stopped"
config.task_status.SUCCESS = "success"
config.task_status.FAILURE = "failure"

config.project_name = "apy"
config.workspace_path = os.environ["HOME"]
config.log_path = os.path.join(config.workspace_path, "python_project", "static", "log")
config.upload_path = os.path.join(config.workspace_path, "python_project", "static", "upload")
config.temp_path = os.path.dirname(os.path.abspath(__file__))
print(config.temp_path)
print(config.workspace_path)
print(config.upload_path)

config.database = Constants()
config.database.NAME = f"{config.project_name}.db"
config.database.PATH = os.path.join(config.workspace_path, "database")

