import os, requests
from dotenv import load_dotenv
load_dotenv()

r = requests.post(
    "https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:generateContent",
    headers={"x-goog-api-key": os.getenv("GEMINI_API_KEY")},
    json={"contents": [{"parts": [{"text": "Xin chào"}]}]},
)
print(r.status_code)
print(r.text[:500])