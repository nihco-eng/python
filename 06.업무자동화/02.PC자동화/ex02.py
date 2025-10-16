import pyautogui

# pyautogui.sleep(3)
aw = pyautogui.getActiveWindow()
# print(aw.title)
# print(aw.size)


# pyautogui.moveTo(aw.left+80, aw.top+30, duration=1)
# pyautogui.click(aw.left+80, aw.top+30, duration=1)

windows = pyautogui.getWindowsWithTitle('제목 없음')
for w in windows:
    print(w)

w1 = windows[1]
if w1.isActive == False:
    w1.activate()

if w1.isMaximized == False:
    w1.maximize()

pyautogui.sleep(1)

if w1.isMinimized == False:
    w1.minimize()

w1.close()