
import os
import json
import mss
import pytesseract

from PIL import Image
from google import genai
from google.genai import types

# Tesseract installation path
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

# Gemini API setup
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("Gemini API key not found!")
    raise SystemExit

client = genai.Client(api_key=api_key)

# Capture the primary monitor
print("Capturing screen...")

with mss.MSS() as screenshot:
    captured_image = screenshot.grab(screenshot.monitors[1])

    image = Image.frombytes(
        "RGB",
        captured_image.size,
        captured_image.rgb
    )

# Extract visible text
print("Reading screen with OCR...")

screen_text = pytesseract.image_to_string(
    image,
    lang="eng"
)

if not screen_text.strip():
    print("No readable text detected.")
    raise SystemExit

print("\nOCR TEXT DETECTED")
print("-----------------")
print(screen_text)

# Analyze authorized practice material
print("\nAnalyzing practice material with Gemini...")


import time

response = None

for attempt in range(3):
    try:
        print(f"Gemini attempt {attempt + 1}/3...")

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=f"""
            Analyze this authorized practice material.

            Identify the question and displayed options.
            Explain the relevant concepts.
            Do not guess if text is unclear.

            Return JSON containing:
            - question (string)
            - options (array of strings)
            - explanation (string)

            Screen text:
            {screen_text}
            """,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema={
                    "type": "OBJECT",
                    "properties": {
                        "question": {"type": "STRING"},
                        "options": {
                            "type": "ARRAY",
                            "items": {"type": "STRING"}
                        },
                        "explanation": {"type": "STRING"}
                    },
                    "required": [
                        "question",
                        "options",
                        "explanation"
                    ]
                }
            )
        )

        break

    except Exception as error:
        print("Gemini temporarily unavailable:", error)

        if attempt < 2:
            print("Retrying in 5 seconds...")
            time.sleep(5)

if response is None:
    print("Gemini is unavailable. Please try again later.")
    raise SystemExit

result = json.loads(response.text)

print("\nGHOSTDOT OCR + GEMINI RESULT")
print("----------------------------")
print(json.dumps(result, indent=4))
