
import requests
import zipfile
import os
import logging
from datetime import datetime
from logging.handlers import RotatingFileHandler

class Utils:
    def __init__(self, device):
        self.device = device

    def dict_to_rect(self, dic):
        sx = 0 if 'sx' not in dic.keys() else dic['sx'] if dic['sx'] >= 1 else self.device.width * dic['sx'] if dic['sx'] >= 0 else self.device.width + self.device.width * dic['sx'] if dic['sx'] > -1 else self.device.width + dic['sx']
        sy = 0 if 'sy' not in dic.keys() else dic['sy'] if dic['sy'] >= 1 else self.device.height * dic['sy'] if dic['sy'] >= 0 else self.device.height + self.device.height * dic['sy'] if dic['sy'] > -1 else self.device.height + dic['sy']
        ex = self.device.width if 'ex' not in dic.keys() else dic['ex'] if dic['ex'] >= 1 else self.device.width * dic['ex'] if dic['ex'] >= 0 else self.device.width + self.device.width * dic['ex'] if dic['ex'] > -1 else self.device.width + dic['ex']
        ey = self.device.height if 'ey' not in dic.keys() else dic['ey'] if dic['ey'] >= 1 else self.device.height * dic['ey'] if dic['ey'] >= 0 else self.device.height + self.device.height * dic['ey'] if dic['ey'] > -1 else self.device.height + dic['ey']
        return {'sx': sx, 'sy': sy, 'ex': ex, 'ey': ey}


class Constants:
    def __getattr__(self, key):
        if key not in self.__dict__:
            return None
        return self.__dict__[key]
    
    def __setattr__(self, key, value):
        if key not in self.__dict__:
            self.__dict__[key] = value

class Logger:
    def __init__(self, name='app', log_dir='logs', level=logging.INFO):
        self.name = name
        self.log_dir = log_dir
        self.level = level
        self.log_file = None
        self.logger = self.__setup_logger()

    def __setup_logger(self):
        if not os.path.exists(self.log_dir):
            os.makedirs(self.log_dir)

        logger = logging.getLogger(self.name)
        logger.setLevel(self.level)
        logger.propagate = False

        if not logger.handlers:
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )

            console_handler = logging.StreamHandler()
            console_handler.setLevel(self.level)
            console_handler.setFormatter(formatter)
            logger.addHandler(console_handler)

            log_file = os.path.join(self.log_dir, f'{self.name}_{datetime.now().strftime("%Y-%m-%d_%H_%M_%S")}.log')
            self.log_file = log_file

            file_handler = RotatingFileHandler(
                log_file,
                maxBytes=10*1024*1024,
                backupCount=5
            )
            file_handler.setLevel(self.level)
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)

        return logger

    def clear_logger(self):
        if self.logger is None:
            return
        for handler in self.logger.handlers[:]:
            self.logger.removeHandler(handler)
            handler.close()
        self.logger.handlers.clear()

    def debug(self, message, *args, **kwargs):
        self.logger.debug(message, *args, **kwargs)

    def info(self, message, *args, **kwargs):
        self.logger.info(message, *args, **kwargs)

    def warning(self, message, *args, **kwargs):
        self.logger.warning(message, *args, **kwargs)

    def error(self, message, *args, **kwargs):
        self.logger.error(message, *args, **kwargs)

    def critical(self, message, *args, **kwargs):
        self.logger.critical(message, *args, **kwargs)

    def exception(self, message, *args, **kwargs):
        self.logger.exception(message, *args, **kwargs)

def extract_zip(zip_file):
    zip_dir = os.path.dirname(zip_file)
    zip_name = os.path.basename(zip_file).split('.')[0]
    zip_path = os.path.join(zip_dir, zip_name)
    os.makedirs(zip_path, exist_ok=True)
    with zipfile.ZipFile(zip_file, 'r') as zip_ref:
        zip_ref.extractall(zip_path)
    return zip_path


def captureScreen(save_image=1, save_storage=2):
    res = requests.get(f"http://localhost:9876/api/capture/{save_image}/{save_storage}").json()
    if res["code"] == 0:
        return res["data"]
    return {"filePath": "", "width": 0, "height": 0}
