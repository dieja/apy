from libs import img
import cv2


class ByImg:
    def __init__(self, device):
        self.device = device

    @staticmethod
    def find_template_in_image(image_path, template_path, threshold=0.96, gray=False):
        return img.find_template_in_image_by_opencv(image_path, template_path, threshold, gray)

    def find_screen_image(self, template_path, threshold=0.96, gray=False):
        file_path = self.device.capture_screen()
        return self.find_template_in_image(file_path, template_path, threshold, gray)

    def find_screen_image_in_rect(self, template_path, rect, threshold=0.96, gray=False):
        rect = self.device.crop_screenshot(rect)
        result = self.find_template_in_image(self.device.crop_screenshot_path, template_path, threshold, gray)
        if result:
            return {
                'sx': rect['sx'] + result['sx'],
                'ex': rect['sx'] + result['ex'],
                'sy': rect['sy'] + result['sy'],
                'ey': rect['sy'] + result['ey'],
                'cx': rect['sx'] + result['cx'],
                'cy': rect['sy'] + result['cy'],
            }
    
    @staticmethod
    def assert_color_in_image_at_pos(image_path, color, pos, offset=5):
        return img.assert_color_in_image_at_pos_by_opencv(image_path, color, pos, offset)
    
    def assert_screen_color_at_pos(self, color, pos, offset=5):
        file_path = self.device.capture_screen()
        return self.assert_color_in_image_at_pos(file_path, color, pos, offset)


