import os
from google import genai

client = genai.Client()
resp = client.models.generate_content(model=os.environ["GEMINI_MODEL"], contents="say hi")
print(resp.text)