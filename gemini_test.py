
import os
from google import genai

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("API key not found. Please configure GEMINI_API_KEY.")
else:
    client = genai.Client(api_key=api_key)

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents="Say hello to GhostDot AI in one short sentence."
    )

    print(response.text)
