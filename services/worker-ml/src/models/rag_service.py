import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.schema import HumanMessage

class VSenseAI:
    def __init__(self):
        # This uses your API key from the .env file
        self.llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash")

    def ask_question(self, question, transcript_text):
        prompt = f"""
        You are V-SENSE AI, a professional video assistant. 
        Use the following transcript to answer the user's question.
        
        Transcript: {transcript_text}
        
        Question: {question}
        """
        response = self.llm.invoke([HumanMessage(content=prompt)])
        return response.content