from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv()

llm = ChatOpenAI(
    model="gpt-6-luna",
    temperature=1) #temperature=1 default of gpt luna 6 