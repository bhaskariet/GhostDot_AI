
import win32gui

def find_chrome_windows(hwnd, results):
    if win32gui.IsWindowVisible(hwnd):
        title = win32gui.GetWindowText(hwnd)

        if "chrome" in title.lower():
            results.append((hwnd, title))


chrome_windows = []

win32gui.EnumWindows(
    find_chrome_windows,
    chrome_windows
)

print("CHROME WINDOWS FOUND")
print("--------------------")

for hwnd, title in chrome_windows:
    print("Window ID:", hwnd)
    print("Title:", title)

if not chrome_windows:
    print("No visible Chrome window found.")
