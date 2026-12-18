
import mss
import pytesseract
from PIL import Image

# Connect Python to Tesseract
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

# Capture the primary monitor
with mss.MSS() as screenshot:
    captured_image = screenshot.grab(screenshot.monitors[1])

    # Convert MSS image into a Pillow image
    image = Image.frombytes(
        "RGB",
        captured_image.size,
        captured_image.rgb
    )

    # Recognize visible text
    text = pytesseract.image_to_string(
        image,
        lang="eng"
    )

    print("TEXT DETECTED ON SCREEN:")
    print("-----------------------")
    print(text)
