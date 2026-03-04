# check_openai.py
from dotenv import load_dotenv
import os
import openai
load_dotenv()
k = os.getenv("OPENAI_API_KEY")
print("OPENAI_API_KEY:", "FOUND" if k else "MISSING")
if k:
    openai.api_key = k
    try:
        resp = openai.ChatCompletion.create(
            model=os.getenv("OPENAI_MODEL","gpt-4o-mini"),
            messages=[{"role":"user","content":"Say hello for MindMate demo."}],
            max_tokens=20
        )
        print("API response OK. Sample:", resp["choices"][0]["message"]["content"])
    except Exception as e:
        print("OpenAI test failed:", e)
