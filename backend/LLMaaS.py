from dotenv import load_dotenv
import os
from langchain_groq import ChatGroq

def GroqLLM(model):
    load_dotenv()
    os.environ["GROQ_API_KEY"]=os.getenv("GROQ_API_KEY")
    return ChatGroq(model=model, timeout=10)