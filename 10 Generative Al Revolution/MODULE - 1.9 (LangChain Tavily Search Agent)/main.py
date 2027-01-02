from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent
from langchain.tools import tool
from langchain.messages import  HumanMessage
from dotenv import load_dotenv
from tavily  import TavilyClient
import os  

load_dotenv()

tavily_client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

@tool
def surfInternet(query :str):
    """Use this tool for getting the latest information from the internet"""
    
    result = tavily_client.search(query=query)
    
    return str(result)

while True:
    user = input("Enter Prompt : ")

    model = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")

    agent = create_agent(model=model,tools=[surfInternet])

    response =  agent.invoke({"messages":[HumanMessage(content=user)]})
    print()
    print("AI\n")
    print(response["messages"][-1].text)
    print("\n")