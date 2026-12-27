from google import genai
import os 
from dotenv import load_dotenv

load_dotenv()

while True:
    client =  genai.Client(api_key=os.getenv("GEMINI_API_KEY"))#paste your API Key 

    user_input = input("Enter Your Prompt : ")

    response = client.models.generate_content(
        model="gemini-3.1-flash-lite",
        contents = user_input
        )
    print()
    print(f"{"="*25}Your Answer{"="*25}")
    print()
    print(response.text)
    print()
    print()