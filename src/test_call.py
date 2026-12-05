import time

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

MODELS_TO_TEST = [
    "gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite",
    "gemini-2.5-flash",
    "gemini-3.5-flash",
    "gemini-3.6-flash",
    "gemini-3.8-flash",
]
TIMEOUT_SECONDS = 120

client = genai.Client(
    http_options=types.HttpOptions(timeout=TIMEOUT_SECONDS * 1000)
)

for model in MODELS_TO_TEST:
    print("\n=== Testing", model, flush=True)
    start = time.time()
    try:
        response = client.models.generate_content(
            model=model,
            contents="Write a Python function that adds two numbers. Code only.",
        )
        took = round(time.time() - start, 1)
        text = (response.text or "").strip()
        print(f"OK after {took}s | answer length: {len(text)} characters", flush=True)
        print(text[:200], flush=True)
    except Exception as e:
        took = round(time.time() - start, 1)
        print(f"ERROR after {took}s: {str(e)[:300]}", flush=True)
    time.sleep(13)   # stay under the free-tier per-minute limit

print("\nDone.", flush=True)