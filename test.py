from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv(override=True)
grok_api_key = os.getenv("GROK_API_KEY")

def test_grok():
    print("Testing Grok...")
    client = OpenAI(
        api_key=grok_api_key,  # replace with your real key
        base_url="https://api.x.ai/v1"   # <-- Grok endpoint"
    )

    try:

        response = client.chat.completions.create(
            model="grok-4-fast",   # <-- Grok model,
            messages=[
                {"role": "system", "content": "You are a helpful assistant"},
                {"role": "user", "content": "Hello"},
            ],
            stream=False
        )
        print(response.choices[0].message.content)

    except Exception as e:
        print("Error:", e)

if __name__ == "__main__":
    test_grok()