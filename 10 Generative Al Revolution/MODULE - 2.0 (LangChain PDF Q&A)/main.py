from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.document_loaders import PyPDFLoader 
from langchain.messages import HumanMessage,SystemMessage,AIMessage

load_dotenv()

loader = PyPDFLoader("AI Agents.pdf",mode="single")
docs = loader.load()
story = docs[0].page_content

model = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")

user = input("Enter Prompt : ")

response = model.invoke(
    SystemMessage("<story>" + story + "</story>"),
    HumanMessage(content=user)
)

print(response.text)