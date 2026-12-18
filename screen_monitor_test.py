
import time
import re
import mss
import pytesseract

from PIL import Image

# Tesseract OCR location
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)


def normalize_text(text):
    """Clean OCR text to make comparisons easier."""
    text = text.lower()
    text = re.sub(r"\s+", " ", text)
    return text.strip()


print("GHOSTDOT SCREEN MONITOR")
print("-----------------------")
print("Monitoring your visible screen.")
print("Open Chrome and display an authorized practice question.")
print("Press CTRL+C in the terminal to stop.\n")

previous_text = ""

try:
    with mss.MSS() as screenshot:

        while True:
            # Capture the primary monitor
            captured = screenshot.grab(screenshot.monitors[1])

            image = Image.frombytes(
                "RGB",
                captured.size,
                captured.rgb
            )

            # Read visible screen text
            current_text = pytesseract.image_to_string(
                image,
                lang="eng"
            )

            cleaned_text = normalize_text(current_text)

            # Report only meaningful changes
            if cleaned_text != previous_text:
                print("\n[SCREEN CHANGE DETECTED]")
                print("------------------------")
                print(current_text)

                previous_text = cleaned_text

            time.sleep(3)

except KeyboardInterrupt:
    print("\nScreen monitoring stopped.")
