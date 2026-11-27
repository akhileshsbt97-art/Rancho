from dotenv import load_dotenv
import os
from langchain.chat_models import init_chat_model

load_dotenv()
os.environ["GROQ_API_KEY"]=os.getenv("GROQ_API_KEY")

model= init_chat_model("groq:openai/gpt-oss-120b")

while True :
    question = input("Ask question: ")

    if question.lower() == "exit":
        print("Goodbye!")
        break

    response = model.invoke(question)
    print(response.content)