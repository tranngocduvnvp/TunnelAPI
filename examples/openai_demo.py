from openai import OpenAI
import os

# Configuration
API_BASE_URL = "http://localhost:8000/v1"
API_KEY = "sk-tunnel-Z2zdp_2aMQ4kCbTvdzeROg" # Replace with a key from http://localhost:3000/settings

# Initialize Client
client = OpenAI(
    base_url=API_BASE_URL,
    api_key=API_KEY
)

print(f"Connecting to {API_BASE_URL}...")

try:
    # 1. List Models
    print("\n--- Listing Models ---")
    models = client.models.list()
    for model in models.data:
        print(f"- {model.id}")

    # 2. Chat Completion
    print("\n--- Sending Chat Request (Gemini 3 Pro) ---")
    response = client.chat.completions.create(
        model="gemini-3-pro",
        messages=[
            {"role": "user", "content": "Bạn có biết Việt Nam không?"}
        ]
    )
    
    print("Response:")
    print(response.choices[0].message.content)
    
    # 3. Usage
    print("\n--- Usage ---")
    print(response.usage)

except Exception as e:
    print(f"Error: {e}")
