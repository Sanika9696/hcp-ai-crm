import os
from fastapi import FastAPI, Depends, Body
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from database import engine, Base, get_db
from routers import interactions
from agent.graph import create_agent_graph
from schemas import ChatRequest, ChatResponse
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
import json

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="HCP AI CRM API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(interactions.router)

@app.post("/api/chat", response_model=ChatResponse)
def chat_endpoint(request: ChatRequest, db: Session = Depends(get_db)):
    graph = create_agent_graph(db)
    
    # Format history
    messages = []
    for msg in request.history:
        if msg["role"] == "user":
            messages.append(HumanMessage(content=msg["content"]))
        else:
            # We don't necessarily reconstruct complex tool messages here for simplicity
            # unless needed for context. For now, just AIMessages.
            messages.append(AIMessage(content=msg["content"]))
    
    messages.append(HumanMessage(content=request.message))
    
    # Run the graph
    result = graph.invoke({"messages": messages})
    
    final_message = result["messages"][-1]
    response_text = final_message.content
    
    # Look for tool usage to extract form_data
    form_data = None
    tool_used = None
    interaction_id = request.interaction_id
    
    # Iterate backwards to find the last tool call and its result
    for msg in reversed(result["messages"]):
        print(f"DEBUG: Processing message type: {type(msg)}, content: {msg.content}")
        if isinstance(msg, ToolMessage):
            try:
                data = json.loads(msg.content)
                print(f"DEBUG: Parsed ToolMessage data: {data}")
                if isinstance(data, dict):
                    # Check if it's interaction data from log_interaction tool
                    if "interaction_id" in data or "hcp_name" in data:
                        form_data = data
                        interaction_id = data.get("interaction_id")
                        print(f"DEBUG: Found interaction data! form_data: {form_data}")
                        # Find the tool name from the corresponding AIMessage
                        # (The message before ToolMessage in a typical flow)
                        pass
            except Exception as e:
                print(f"DEBUG: Error parsing ToolMessage: {e}")
                continue
        if isinstance(msg, AIMessage) and msg.tool_calls:
            tool_used = msg.tool_calls[0]["name"]
            print(f"DEBUG: Found tool used: {tool_used}")

    return ChatResponse(
        response=response_text,
        form_data=form_data,
        interaction_id=interaction_id,
        tool_used=tool_used
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
