
from libs import actions
from libs.utils import Utils, captureScreen
from libs.byImg import ByImg
from PIL import Image
import os


class Device:
    def __init__(self, workspace_path):
        self.width, self.height = self.get_display_wh()
        self.utils = Utils(self)
        self.byImg = ByImg(self)
        self.workspace_path = workspace_path
        self.crop_screenshot_path = os.path.join(self.workspace_path, 'crop_screenshot.png')
    
    def get_display_wh(self):
        import sql
        device_info = sql.get_device_info()["data"]
        if not device_info.get('width'):
            return 0, 0
        width = device_info.get('width')
        height = device_info.get('height')
        return width, height
    
    def dict_to_rect(self, dic):
        return self.utils.dict_to_rect(dic)
    
    def capture_screen(self):
        res = captureScreen()
        if res['width']:
            return res['filePath']
    
    def crop_screenshot(self, rect):
        file_path = self.capture_screen()
        if file_path and rect:
            rect = self.utils.dict_to_rect(rect)
            img = Image.open(file_path)
            img = img.crop((rect['sx'], rect['sy'], rect['ex'], rect['ey']))
            img.save(self.crop_screenshot_path)
            return rect
    
    def find_screen_image(self, image, threshold=0.8, gray=False):
        return self.byImg.find_screen_image(image, threshold ,gray)

    def find_screen_image_in_rect(self, image, rect, threshold=0.8, gray=False):
        return self.byImg.find_screen_image_in_rect(image, rect, threshold, gray)
    
    def assert_screen_color(self, color, pos, offset):
        return self.byImg.assert_screen_color_at_pos(color, pos, offset)
    
    def click(self, x, y, duration=200):
        return actions.click(x, y, duration)
    
    def swipe(self, startX, startY, endX, endY, duration=1000):
        return actions.swipe(startX, startY, endX, endY, duration)
    
    def back(self):
        return actions.back()
    
    def home(self):
        return actions.home()
        
    def recent(self):
        return actions.recent()
        
    def powerDialog(self):
        return actions.powerDialog()
        
    def notificationBar(self):
        return actions.notificationBar()
        
    def quickSettings(self):
        return actions.quickSettings()
        
    def splitScreen(self):
        return actions.splitScreen()
        
    def lockScreen(self):
        return actions.lockScreen()

