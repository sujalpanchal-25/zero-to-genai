from google import genai
import os
from dotenv import load_dotenv

load_dotenv()

client =  genai.Client(api_key=os.getenv("GEMINI_API_KEY"))#paste your API Key 

response = client.models.generate_content(
    model="gemini-3.1-flash-lite",
    contents="define Genai in short?"
    )

print(response.text)