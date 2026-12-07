from dotenv import load_dotenv
from openai import OpenAI
import os

load_dotenv()

client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)
messages = [
    {
        "role": "system",
        "content": "You are an AI automation expert in Pakistan."
    }
]

while True:
    user_input = input("You: ")
    if user_input.lower() == "quit":
        print("Chatbot closed. Goodbye!")
        break    
    messages.append({
        "role": "user",
        "content": user_input
    })

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=messages
    )

    assistant_reply = response.choices[0].message.content

    print(f"Chatbot: {assistant_reply}")

    messages.append({
        "role": "assistant",
        "content": assistant_reply
    })
