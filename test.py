from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv(override=True)

deepseek_api_key = os.getenv("DEEPSEEK_API_KEY")

client = OpenAI(
    api_key=deepseek_api_key,  # replace with your real key
    base_url="https://api.deepseek.com"
)

try:

    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": "You are a helpful assistant"},
            {"role": "user", "content": "Hello"},
        ],
        stream=False
    )
    print(response.choices[0].message.content)

except Exception as e:
    print("Error:", e)
