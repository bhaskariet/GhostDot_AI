
import sys
import io
import os
import base64
import threading

import win32gui
import win32process
import psutil

from PIL import ImageGrab

from google import genai
from google.genai import types

from PyQt6.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton, QHBoxLayout
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QFont


MODEL = "gemini-3.5-flash-lite"

PROMPT = """
This image contains instructor-approved multiple-choice practice material.

Read the visible questions and their options carefully.
Determine the correct option for each readable question.
Count options from top to bottom, starting at 1.
If options are arranged horizontally, count left to right.
Ignore question numbers and option labels when counting positions.

Return ONLY the option positions in screen order.
Example: 2
Example: 1, 3
If no question or answer is clearly readable, return UNCLEAR.
Do not explain your answer.
"""


def find_chrome_window():
    windows = []

    def callback(hwnd, _):
        if not win32gui.IsWindowVisible(hwnd):
            return

        if win32gui.IsIconic(hwnd):
            return

        try:
            _, pid = win32process.GetWindowThreadProcessId(hwnd)
            process = psutil.Process(pid)

            if process.name().lower() != "chrome.exe":
                return

            left, top, right, bottom = win32gui.GetWindowRect(hwnd)
            area = max(0, right - left) * max(0, bottom - top)

            if area > 0:
                windows.append((area, hwnd))

        except Exception:
            pass

    win32gui.EnumWindows(callback, None)

    if not windows:
        return None

    return max(windows)[1]


class GeminiWorker(QThread):
    result_ready = pyqtSignal(str)

    def __init__(self, hwnd):
        super().__init__()
        self.hwnd = hwnd

    def run(self):
        try:
            if not win32gui.IsWindow(self.hwnd):
                self.result_ready.emit("UNCLEAR")
                return

            left, top, right, bottom = win32gui.GetClientRect(self.hwnd)

            if right <= left or bottom <= top:
                self.result_ready.emit("UNCLEAR")
                return

            point1 = win32gui.ClientToScreen(
                self.hwnd, (left, top)
            )
            point2 = win32gui.ClientToScreen(
                self.hwnd, (right, bottom)
            )

            image = ImageGrab.grab(
                bbox=(
                    point1[0],
                    point1[1],
                    point2[0],
                    point2[1]
                )
            ).convert("RGB")

            image.thumbnail((2000, 2000))

            buffer = io.BytesIO()
            image.save(buffer, format="JPEG", quality=90)

            image_bytes = buffer.getvalue()

            api_key = os.environ.get("GEMINI_API_KEY")

            if not api_key:
                self.result_ready.emit("NO KEY")
                return

            client = genai.Client(api_key=api_key)

            response = client.models.generate_content(
                model=MODEL,
                contents=[
                    types.Part.from_bytes(
                        data=image_bytes,
                        mime_type="image/jpeg"
                    ),
                    PROMPT
                ]
            )

            answer = (response.text or "").strip()

            if answer.upper() == "UNCLEAR":
                self.result_ready.emit("UNCLEAR")
                return

            if answer.upper().startswith("ANSWER:"):
                answer = answer.split(":", 1)[1].strip()

            import re

            if re.fullmatch(r"\d+(?:\s*,\s*\d+)*", answer):
                self.result_ready.emit(answer)
            else:
                self.result_ready.emit("UNCLEAR")

        except Exception as error:
            print("GhostDot error:", error)
            self.result_ready.emit("ERROR")


class GhostDot(QWidget):

    def __init__(self):
        super().__init__()

        self.setWindowFlags(
          Qt.WindowType.FramelessWindowHint |
           Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Window
)

        self.setAttribute(
            Qt.WidgetAttribute.WA_TranslucentBackground
        )

        self.setFixedSize(104, 36)

        self.setStyleSheet("""
            QWidget#bubble {
                background-color: #242424;
                border-radius: 18px;
            }
        """)

        self.setObjectName("bubble")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(9, 2, 5, 2)
        layout.setSpacing(5)

        self.label = QLabel("•")
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label.setStyleSheet(
            "color: white; background: transparent;"
        )
        self.label.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        self.label.setAttribute(
            Qt.WidgetAttribute.WA_TransparentForMouseEvents
        )

        self.refresh_button = QPushButton("↻")
        self.refresh_button.setFixedSize(25, 25)
        self.refresh_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )
        self.refresh_button.setStyleSheet("""
          QPushButton {
          background-color: transparent;
          color: white;
         border: none;
         border-radius: 13px;
         font-size: 16px;
         font-weight: bold;
    }
    QPushButton:hover {
        color: #aaaaaa;
    }
    QPushButton:disabled {
        color: #777777;
    }
""")

        layout.addWidget(self.label, 1)
        layout.addWidget(self.refresh_button)

        self.refresh_button.clicked.connect(self.capture_screen)

        self.old_position = None
        self.worker = None

        self.move(1100, 100)

    def capture_screen(self):
        hwnd = find_chrome_window()

        if hwnd is None:
            self.label.setText("NO")
            return

        self.refresh_button.setEnabled(False)
        self.label.setText("…")

        # Hide GhostDot so it is not included in the capture.
        self.hide()

        # Give Chrome time to become visible again.
        from PyQt6.QtCore import QTimer
        QTimer.singleShot(
            500,
            lambda: self.start_capture(hwnd)
        )

    def start_capture(self, hwnd):
        self.worker = GeminiWorker(hwnd)
        self.worker.result_ready.connect(self.show_result)
        self.worker.start()

    def show_result(self, answer):
        self.label.setText(answer)
        self.refresh_button.setEnabled(True)

        self.show()
        self.raise_()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.old_position = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):
        if self.old_position is not None:
            new_position = event.globalPosition().toPoint()
            difference = new_position - self.old_position
            self.move(self.pos() + difference)
            self.old_position = new_position

    def mouseReleaseEvent(self, event):
        self.old_position = None


if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = GhostDot()
    window.show()

    sys.exit(app.exec())
