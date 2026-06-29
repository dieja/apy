
from java import jclass

Actions = jclass("cn.zb.apy.fast_accessibility.FastAccessibilityApi")

def back():
    Actions.back()

def home():
    Actions.home()

def recent():
    Actions.recent()

def powerDialog():
    Actions.powerDialog()

def notificationBar():
    Actions.notificationBar()

def quickSettings():
    Actions.quickSettings()

def splitScreen():
    Actions.splitScreen()

def lockScreen():
    Actions.lockScreen()

def click(x: int, y: int, duration: int = 200):
    Actions.click(x, y, duration)

def swipe(startX: int, startY: int, endX: int, endY: int, duration: int = 1000):
    Actions.swipe(startX, startY, endX, endY, duration)
