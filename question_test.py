
from google import genai
from google.genai import types
import os
import json

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("Gemini API key not found!")
    raise SystemExit

client = genai.Client(api_key=api_key)

question = """
Which of the following are Python data types?

1. int
2. float
3. HTML
4. str

There may be multiple correct answers.
"""

response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=f"""
    Analyze this authorized practice question:
    {question}

   Identify the correct displayed option numbers.

IMPORTANT:
- Use the exact numbers printed beside the options.
- Do NOT use zero-based indexing.
- For example, if options 1, 2 and 4 are correct,
  return [1, 2, 4], NOT [0, 1, 3].
    """,
    config=types.GenerateContentConfig(
        response_mime_type="application/json",
        response_schema={
            "type": "OBJECT",
            "properties": {
                "correct_options": {
                    "type": "ARRAY",
                    "items": {"type": "INTEGER"}
                },
                "multiple_answers": {
                    "type": "BOOLEAN"
                },
                "explanation": {
                    "type": "STRING"
                }
            },
            "required": [
                "correct_options",
                "multiple_answers",
                "explanation"
            ]
        }
    )
)

# Convert Gemini's JSON response into Python data
result = json.loads(response.text)

print("\nGHOSTDOT AI - STRUCTURED RESPONSE")
print("---------------------------------")

print("Correct options:", result["correct_options"])
print("Multiple answers:", result["multiple_answers"])
print("Explanation:", result["explanation"])
