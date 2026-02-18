import sys
sys.path.insert(0, '.')
from decouple import config

GEMINI_API_KEY = config('GEMINI_API_KEY', default='')
if not GEMINI_API_KEY:
    print("Warning: GEMINI_API_KEY not configured. Please set it in your .env file")
    sys.exit(0)

import google.genai as genai

client = genai.Client(api_key=GEMINI_API_KEY)

# Try different API formats
try:
    # Try 1: model as keyword arg
    response = client.models.generate_content(
        model='gemini-2.0-flash',
        contents='Hello'
    )
    print("Success (format 1)! Response:", response.text[:100])
except Exception as e:
    print(f"Format 1 Error: {type(e).__name__}: {str(e)}")

try:
    # Try 2: just contents
    response = client.models.generate_content(
        contents='Hello'
    )
    print("Success (format 2)! Response:", response.text[:100])
except Exception as e:
    print(f"Format 2 Error: {type(e).__name__}: {str(e)}")

try:
    # Try 3: using a specific method
    response = client.models.generate_content(contents='Hello')
    print("Success (format 3)! Response:", response.text[:100])
except Exception as e:
    print(f"Format 3 Error: {type(e).__name__}: {str(e)}")
