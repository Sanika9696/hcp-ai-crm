from pydantic import BaseModel
from typing import List, Optional, Any
from datetime import date, datetime

class InteractionBase(BaseModel):
    hcp_name: Optional[str] = None
    date: Optional[date] = None
    product_discussed: Optional[str] = None
    sentiment: Optional[str] = None
    interaction_type: Optional[str] = None
    materials_shared: Optional[List[str]] = []
    notes: Optional[str] = None
    status: Optional[str] = "Draft"

class InteractionCreate(InteractionBase):
    pass

class InteractionUpdate(InteractionBase):
    pass

class InteractionOut(InteractionBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class ChatRequest(BaseModel):
    message: str
    interaction_id: Optional[int] = None
    history: Optional[List[dict]] = []

class ChatResponse(BaseModel):
    response: str
    form_data: Optional[dict] = None
    interaction_id: Optional[int] = None
    tool_used: Optional[str] = None
