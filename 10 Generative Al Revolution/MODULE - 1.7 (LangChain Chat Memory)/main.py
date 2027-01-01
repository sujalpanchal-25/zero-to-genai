from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.messages import AIMessage,HumanMessage

load_dotenv()

model = ChatGoogleGenerativeAI(model = "gemini-3.5-flash-lite")

message = []

while True:
    user_input = input("Enter Prompt : ")
    
    message.append(HumanMessage(user_input))
    
    response = model.invoke(message)
    
    message.append(AIMessage(response.content))
    
    print()
    print(response.text)
    print()
    print()