from dotenv import load_dotenv
from langchain_mistralai.chat_models import ChatMistralAI
from langchain.chat_models import init_chat_model
import os

load_dotenv()

api_key = os.environ["MISTRAL_API_KEY"]

model = ChatMistralAI(model = "mistral-5-0-flash")
#model = init_chat_model(
#   "mistral-small-latest",
#   model_provider="mistralai",
#   api_key=api_key     
#)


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