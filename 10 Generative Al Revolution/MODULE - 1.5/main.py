from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.chat_models import init_chat_model
import os


load_dotenv()

api_key = os.environ["GEMINI_API_KEY"] 

#model = ChatGoogleGenerativeAI(model = "gemini-3.1-flash-lite")
model = init_chat_model("gemini-3.1-flash-lite",model_provider="google_genai",api_key=api_key)

while True:
    user_input = input("Enter Your prompt: ")
    print()
    print("="*80)
    if user_input.lower() == "exit":
        break

    response = model.invoke(user_input)

    print("\nAI:", response.text)
    print()
    print("="*80)
    print()