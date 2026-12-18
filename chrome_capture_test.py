
import time
import win32gui
import win32process
import win32con
import psutil


def find_chrome_windows(hwnd, results):

    if not win32gui.IsWindowVisible(hwnd):
        return

    class_name = win32gui.GetClassName(hwnd)

    if class_name != "Chrome_WidgetWin_1":
        return

    _, process_id = win32process.GetWindowThreadProcessId(hwnd)

    try:
        process = psutil.Process(process_id)

        if process.name().lower() == "chrome.exe":
            title = win32gui.GetWindowText(hwnd)

            if title:
                results.append((hwnd, title))

    except (psutil.NoSuchProcess, psutil.AccessDenied):
        pass


print("GHOSTDOT CHROME WINDOW DETECTOR")
print("--------------------------------")

try:
    while True:

        chrome_windows = []

        win32gui.EnumWindows(
            find_chrome_windows,
            chrome_windows
        )

        foreground = win32gui.GetForegroundWindow()

        selected = next(
            (item for item in chrome_windows if item[0] == foreground),
            None
        )

        if selected:
            hwnd, title = selected

            print("\nACTIVE CHROME WINDOW:")
            print(title)
            print("Window ID:", hwnd)

        else:
            print("\nChrome is not currently the active window.")

        time.sleep(3)

except KeyboardInterrupt:
    print("\nDetection stopped.")
