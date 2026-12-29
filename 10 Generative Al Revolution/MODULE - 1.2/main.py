from google import genai
from dotenv import load_dotenv
import os
load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

message = []
while True:
    user_input = input("Enter Your Prompt : ")

    message.append(
        {"role"    :"user",
         "content":user_input}
    )

    response = client.models.generate_content(
        model = "gemini-3.1-flash-lite",
        contents=list(map(lambda message: message["role"] + " : " + message["content"],message))
    )

    message.append(
        {"role" : "AI",
         "content" : response.text
         }
    )

    print()
    print(f"{"="*25}Your Answer{"="*25}")
    print()
    print(response.text)
    print()
    print()