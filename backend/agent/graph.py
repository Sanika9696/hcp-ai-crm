import os
from typing import TypedDict, Annotated, List, Union
from langgraph.graph import StateGraph, START, END, MessagesState
from langgraph.prebuilt import ToolNode
from langchain_groq import ChatGroq
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from agent.tools import create_tools
from sqlalchemy.orm import Session

# Load API Key
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

def create_agent_graph(db: Session):
    llm = ChatGroq(model="llama-3.1-8b-instant", groq_api_key=GROQ_API_KEY)
    tools = create_tools(db)
    llm_with_tools = llm.bind_tools(tools)

    def call_model(state: MessagesState):
        messages = state['messages']
        system_prompt = (
            "You are an AI assistant for a pharma CRM system helping field sales reps "
            "log and manage HCP interactions. Use the appropriate tool for each request. "
            "CRITICAL: When using log_interaction tool, call it like this: log_interaction(text='the entire user message here'). "
            "NEVER try to extract fields yourself - the tool handles extraction. "
            "Always return a friendly confirmation after using a tool."
        )
        if not any(isinstance(m, HumanMessage) for m in messages):
             # Ensure system prompt is considered if needed, though MessagesState is mainly history
             pass
        
        # Add system message to the start of the list for the LLM call
        response = llm_with_tools.invoke([("system", system_prompt)] + messages)
        return {"messages": [response]}

    # Define the graph
    workflow = StateGraph(MessagesState)

    # Define nodes
    workflow.add_node("agent", call_model)
    workflow.add_node("tools", ToolNode(tools))

    # Define edges
    workflow.add_edge(START, "agent")
    
    def should_continue(state: MessagesState):
        messages = state['messages']
        last_message = messages[-1]
        if last_message.tool_calls:
            return "tools"
        return END

    workflow.add_conditional_edges("agent", should_continue)
    workflow.add_edge("tools", "agent")

    return workflow.compile()
