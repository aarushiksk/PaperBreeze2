from typing import Dict, Any, Optional, TypedDict
import uuid
from langgraph.graph import StateGraph, END
from agent import summarizer_agent
from agent.reasoning_agent import classify_intent
from utils.retriever import retrieve_context
from google import genai
import os
from .summarizer_agent import SummariserAgent
from dotenv import load_dotenv
load_dotenv()


client = genai.Client(api_key=os.getenv('GEMINI_API_KEY'))



class AgentState(TypedDict):
    query: str
    metadata: Dict[str, Any]
    intent: Optional[str]
    context: Optional[Dict[str, Any]]
    response: Optional[Dict[str, Any]]

class ResearchGraph:
    def __init__(self):
        self.workflow = self._build_workflow()

    def _build_workflow(self):
        workflow = StateGraph(AgentState)

        workflow.add_node("classify_intent", self._classify_intent)
        workflow.add_node("summarizer_agent", self.summarizer_agent)
        workflow.add_node("context_agent", self.context_agent)
        workflow.add_node("table_agent", self.table_agent)

        workflow.add_conditional_edges(
            "classify_intent",
            self._route_by_intent,
            {
                "summariser_task": "summarizer_agent",
                "textual_task": "context_agent",
                "table_task": "table_agent"
            }
        )

        workflow.add_edge("summarizer_agent", END)
        workflow.add_edge("context_agent", END)
        workflow.add_edge("table_agent", END)

        workflow.set_entry_point("classify_intent")
        return workflow.compile()

    def _classify_intent(self, state: AgentState) -> AgentState:
        print("[DEBUG] In classify_intent")
        intent = classify_intent(state["query"])
        print(f"[DEBUG] Intent classified as: {intent}")
        return {**state, "intent": intent}

    def summarizer_agent(self, state: AgentState) -> AgentState:
     print("[DEBUG] In summarizer_agent")
     query = state['query']
     client = genai.Client(api_key=os.getenv('GEMINI_API_KEY'))

     try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=query
        )

        print("[DEBUG] Generated Text:")

        return {
            **state,
            "response": {
                "response": response.candidates[0].content.parts[0].text,
                "context_used": False
            }
        }

     except Exception as e:
         print("[ERROR] Gemini API call failed:", str(e))
         return {
            **state,
            "response": {
                "response": f"Failed to generate summary: {str(e)}",
                "context_used": False
            }
        }

        

    def context_agent(self, state: AgentState) -> AgentState:
        query = state["query"]
        context = retrieve_context(query)

        if context:
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=str(context) + " Please give the answer back to the user in a nice way"
            )
            return {
                **state,
                "context": context,
                "response": {
                    "response": response.candidates[0].content.parts[0].text,
                    "context_used": True
                }
            }
        else:
            return {
                **state,
                "context": None,
                "response": {
                    "response": "No relevant context found. Please rephrase your question.",
                    "context_used": False
                }
            }

    def table_agent(self, state: AgentState) -> AgentState:
        return {
            **state,
            "response": {
                "response": "Table-based answers are not supported yet.",
                "context_used": False
            }
        }

    def _route_by_intent(self, state: AgentState) -> str:
        intent = state.get("intent")
        if intent == "summariser_task":
            return "summariser_task"
        elif intent == "table_task":
            return "table_task"
        else:
            return "textual_task"

    async def process_query(self, query: str, metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        conversation_id = f"conv_{uuid.uuid4().hex[:8]}"
        state: AgentState = {
            "query": query,
            "metadata": metadata or {},
            "intent": None,
            "context": None,
            "response": None
        }
        print("invoking now............")
        result = await self.workflow.invoke(state)
        print(result)

        return {
            "response": result["response"],
            "conversation_id": conversation_id,
            "metadata": {
                "intent": result.get("intent"),
                **(result.get("metadata") or {})
            }
        }
