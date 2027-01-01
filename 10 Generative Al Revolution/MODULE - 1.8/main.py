from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.tools import tool
from dotenv import load_dotenv
from datetime import date
load_dotenv()

@tool
def getcurrentdate():
    """Use this tool for getting the current date"""
    return str(date.today())

model = ChatGoogleGenerativeAI(model = "gemini-3.5-flash-lite")
model = model.bind_tools([getcurrentdate])

response = model.invoke("what is today's date?")

tool_result = getcurrentdate.invoke(response.tool_calls[0]["args"])

secondary_response = model.invoke(
    "Human :- what is today's date?\n"
    + "Tool Result :- " + tool_result
)

print(secondary_response.text)