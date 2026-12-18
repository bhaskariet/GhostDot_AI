
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from google import genai
import json
import os
import re
import time
import threading

api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    raise RuntimeError("GEMINI_API_KEY is not set.")

client = genai.Client(api_key=api_key)
MODEL = "gemini-3.5-flash-lite"

PROMPT = """
You are GhostDot AI, a reader for instructor-approved practice questions.

Find the FIRST complete multiple-choice practice question in the webpage text.
Identify only the options belonging to that question.
Count options from top to bottom, starting at 1.
Options may have letters, numbers, or no labels.
Do not invent missing options or mix options from different questions.
Return ONLY the correct option position(s), like 2 or 1, 3.
If the question or answer is unclear, return UNCLEAR.
Do not include explanations.

WEBPAGE TEXT:
"""

latest_answer = "WAIT"
request_number = 0
answer_lock = threading.Lock()


def get_gemini_answer(page_text):
    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model=MODEL,
                contents=PROMPT + page_text[:12000]
            )

            answer = (response.text or "").strip()

            if not re.fullmatch(
                r"(?:\d+(?:\s*,\s*\d+)*)|UNCLEAR",
                answer
            ):
                return "UNCLEAR"

            return answer

        except Exception as error:
            print("Gemini attempt", attempt + 1, "failed:", error)
            if attempt < 2:
                time.sleep(5 * (attempt + 1))

    return "UNCLEAR"


class GhostDotBridge(BaseHTTPRequestHandler):

    def send_json(self, data):
        body = json.dumps(data).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        if self.path != "/answer":
            self.send_error(404)
            return

        with answer_lock:
            answer = latest_answer

        self.send_json({"answer": answer})

    def do_POST(self):
        global latest_answer, request_number

        if self.path != "/page":
            self.send_error(404)
            return

        try:
            length = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(length))
            page_text = str(data.get("text", ""))[:12000]

            if not page_text.strip():
                self.send_json({"answer": "UNCLEAR"})
                return

            with answer_lock:
                request_number += 1
                my_request = request_number
                latest_answer = "WAIT"

            print("\nPage received. Asking Gemini...")

            answer = get_gemini_answer(page_text)

            with answer_lock:
                if my_request == request_number:
                    latest_answer = answer

            print("GhostDot result:", answer)
            self.send_json({"answer": answer})

        except Exception as error:
            print("Bridge error:", error)
            self.send_json({"answer": "UNCLEAR"})

    def log_message(self, format, *args):
        pass


server = ThreadingHTTPServer(
    ("127.0.0.1", 8765),
    GhostDotBridge
)

print("--------------------------------")
print("GHOSTDOT AI BRIDGE IS RUNNING")
print("Gemini connection: READY")
print("Server: http://127.0.0.1:8765")
print("--------------------------------")

try:
    server.serve_forever()
except KeyboardInterrupt:
    print("\nGhostDot bridge stopped.")
finally:
    server.server_close()
    print("Server closed.")
