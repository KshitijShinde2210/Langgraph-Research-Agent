from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv()

llm = ChatOpenAI(
    model="gpt-6-luna",
    temperature=0) #temperature=0 for deterministic output (scientific reasoning)