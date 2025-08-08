from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.runnables import Runnable

class SummariserAgent:
    def __init__(self, query):
        self.query = query

    def summarize_text(self) -> str:
        llm = ChatGoogleGenerativeAI(
            model='gemini-1.5-flash',
            temperature=0.3,
            max_tokens=2000,
            timeout=None,
            max_entries=2
        )

        prompt = ChatPromptTemplate.from_messages([
            ("system", '''You are a helpful academic content summarizer. You will be given some context
            along with the user's instructions. You have to return the summary in proper bullet points.'''),
            ("human", "Can you please summarize the following text: {text}")
        ])

        chain: Runnable = prompt | llm

        response = chain.invoke({"text": self.query})
        return response.content
