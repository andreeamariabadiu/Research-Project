import os

from dotenv import load_dotenv
from google import genai

load_dotenv()
print("API key found:", bool(os.getenv("GEMINI_API_KEY")), flush=True)

client = genai.Client()
print("Models available for generateContent:", flush=True)
for m in client.models.list():
    if "generateContent" in (m.supported_actions or []):
        print(" ", m.name, flush=True)