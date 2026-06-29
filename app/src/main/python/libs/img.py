
import cv2
import numpy as np


# 查找图片中指定模板的所有匹配位置
# image_path: 图片路径
# template_path: 模板路径
# threshold: 匹配阈值，默认 0.85
# gray: 是否灰度匹配，默认 False
# method: 匹配方法，默认 TM_CCOEFF_NORMED
# 返回值: 匹配结果列表，每个元素为一个字典，包含匹配位置的 sx, sy, ex, ey, cx, cy
def find_template_in_image_by_opencv(image_path, template_path, threshold=0.96, gray=False):
    if gray:
        template = cv2.imread(template_path, cv2.IMREAD_GRAYSCALE)
        image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    else:
        template = cv2.imread(template_path)
        image = cv2.imread(image_path)
    if template is None or image is None:
        return []
    
    print(image_path, template_path)

    h, w = template.shape[:2]
    result = cv2.matchTemplate(image, template, 5)
    locations = np.where(result >= threshold)
    match_results = []
    boxes = []
    for x, y in zip(*locations[::-1]):
        sx = int(x)
        sy = int(y)
        ex = int(x + w)
        ey = int(y + h)
        cx = int(x + w / 2)
        cy = int(y + h / 2)
        match_results.append({
            'sx': sx, 'sy': sy,
            'ex': ex, 'ey': ey,
            'cx': cx, 'cy': cy
        })
        boxes.append([sx, sy, ex, ey])
    boxes = np.array(boxes)
    scores = np.ones(len(boxes))
    indices = cv2.dnn.NMSBoxes(boxes.tolist(), scores.tolist(), threshold, 0.5)
    final_result = []
    for i in indices:
        idx = i[0] if isinstance(i, (list, np.ndarray)) else i
        final_result.append(match_results[idx])
    final_result.sort(key=lambda a: (a["cx"], a["cy"]))
    print(final_result)
    return final_result

# 断言图片在指定位置的颜色是否与指定颜色匹配
# image_path: 图片路径
# color: 颜色字符串，格式为 '#RRGGBB'
# pos: 位置元组，格式为 (x, y)
# offset: 颜色差阈值，默认 5
def assert_color_in_image_at_pos_by_opencv(image_path, color, pos, offset=5):
    image = cv2.imread(image_path)
    if image is None:
        return False
    color = color.lstrip('#')
    r = int(color[0:2], 16)
    g = int(color[2:4], 16)
    b = int(color[4:6], 16)
    x, y = pos
    ib, ig, ir = image[y, x]
    return abs(ir - r) <= offset and abs(ig - g) <= offset and abs(ib - b) <= offset

