from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime

class InteractionBase(BaseModel):
    hcp_name: Optional[str] = ""
    interaction_type: Optional[str] = ""
    date: Optional[str] = ""
    time: Optional[str] = ""
    product_discussed: Optional[str] = ""
    discussion_notes: Optional[str] = ""
    interaction_status: Optional[str] = ""
    reason: Optional[str] = ""
    follow_up: Optional[str] = ""

class InteractionCreate(InteractionBase):
    pass

class InteractionUpdate(InteractionBase):
    summary: Optional[str] = None
    extracted_entities: Optional[Dict[str, Any]] = None

class InteractionResponse(InteractionBase):
    id: int
    summary: Optional[str] = None
    crm_summary: Optional[str] = None
    extracted_entities: Optional[Dict[str, Any]] = None
    key_discussion_points: Optional[list] = None
    next_recommended_action: Optional[str] = None
    follow_up_suggestion: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class ChatRequest(BaseModel):
    message: str
    current_form_state: dict = {}
    thread_id: Optional[str] = "default_thread"
