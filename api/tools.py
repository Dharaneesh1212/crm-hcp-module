import json
import logging
from langchain_groq import ChatGroq
from langchain_core.tools import tool
from pydantic import BaseModel, Field
from typing import Optional
from sqlalchemy.orm import Session
from database import SessionLocal
from models import Interaction
import config

logger = logging.getLogger(__name__)

def get_llm():
    return ChatGroq(model=config.MODEL_NAME, temperature=0)

# Tool 1: Log Interaction
class LogInteractionInput(BaseModel):
    hcp_name: str = Field(description="Name of the Healthcare Professional")
    interaction_type: str = Field(description="Type of interaction")
    date: str = Field(description="Date of interaction")
    time: str = Field(description="Time of interaction")
    product_discussed: str = Field(description="Product discussed")
    discussion_notes: str = Field(description="Raw notes or transcript of the interaction")
    interaction_status: str = Field(description="Determined status of the interaction")
    reason: str = Field(description="Reason for Hold or Rejected status")
    crm_summary: str = Field(default="", description="CRM Summary if already generated")
    key_discussion_points: list = Field(default=[], description="List of key discussion points")
    next_recommended_action: str = Field(default="", description="Next recommended action")
    follow_up_suggestion: str = Field(default="", description="Follow-up suggestion")

@tool("log_interaction", args_schema=LogInteractionInput)
def log_interaction_tool(hcp_name: str, interaction_type: str, date: str, time: str, product_discussed: str, discussion_notes: str, interaction_status: str = "", reason: str = "", crm_summary: str = "", key_discussion_points: list = [], next_recommended_action: str = "", follow_up_suggestion: str = "") -> str:
    """Captures interaction data, auto-fills structured form, and saves new interaction to database."""
    db: Session = SessionLocal()
    try:
        new_interaction = Interaction(
            hcp_name=hcp_name,
            interaction_type=interaction_type,
            date=date,
            time=time,
            product_discussed=product_discussed,
            discussion_notes=discussion_notes,
            interaction_status=interaction_status,
            reason=reason,
            summary=crm_summary,
            crm_summary=crm_summary,
            key_discussion_points=key_discussion_points,
            next_recommended_action=next_recommended_action,
            follow_up_suggestion=follow_up_suggestion,
            extracted_entities={}
        )
        db.add(new_interaction)
        db.commit()
        db.refresh(new_interaction)
        return f"Interaction successfully saved to database with ID {new_interaction.id}."
    except Exception as e:
        db.rollback()
        return f"Error logging interaction: {str(e)}"
    finally:
        db.close()

# Tool 2: Edit Interaction
class EditInteractionInput(BaseModel):
    interaction_id: int = Field(description="The ID of the interaction to edit")
    new_notes: Optional[str] = Field(description="Appended or modified notes", default=None)

@tool("edit_interaction", args_schema=EditInteractionInput)
def edit_interaction_tool(interaction_id: int, new_notes: str = None) -> str:
    """Modifies previously logged interaction data and updates stored information."""
    db: Session = SessionLocal()
    try:
        interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
        if not interaction:
            return f"Interaction with ID {interaction_id} not found."
        
        if new_notes:
            interaction.discussion_notes = str(interaction.discussion_notes) + "\n[Update]: " + new_notes
            
        db.commit()
        return f"Interaction {interaction_id} updated successfully."
    except Exception as e:
        db.rollback()
        return f"Error updating interaction: {str(e)}"
    finally:
        db.close()

# Tool 3: Classify Interaction Status
class ClassifyStatusInput(BaseModel):
    conversation_context: str = Field(description="The conversation or notes to classify")

@tool("classify_interaction_status", args_schema=ClassifyStatusInput)
def classify_interaction_status_tool(conversation_context: str) -> str:
    """Determines if the interaction is Confirmed, Hold, or Rejected, and extracts the Reason when applicable."""
    llm = get_llm()
    prompt = f"""Analyze the following conversation context and classify the interaction status.
Must be exactly one of: "Confirmed", "Hold", "Rejected".
If Hold or Rejected, extract the Reason. If Confirmed, reason must be empty.

Rules:
- "Confirmed": HCP accepted, agreed, interested to prescribe, placed order, or positive decision.
- "Hold": HCP needs more time, wants more evidence, postponed, pending, undecided, or review later.
- "Rejected": HCP declined, not interested, refused, or cancelled.

Conversation Context:
{conversation_context}

Output ONLY valid JSON in this exact format:
{{"interaction_status": "...", "reason": "..."}}
"""
    try:
        response = llm.invoke(prompt).content.strip()
        if response.startswith("```json"):
            response = response.split("```json")[1].split("```")[0].strip()
        elif response.startswith("```"):
            response = response.split("```")[1].strip()
        return response
    except Exception as e:
        return json.dumps({"interaction_status": "", "reason": ""})

# Tool 4: Interaction Validation
class ValidationInput(BaseModel):
    hcp_name: Optional[str] = Field(default="", description="Name of the HCP")
    interaction_type: Optional[str] = Field(default="", description="Type of interaction")
    date: Optional[str] = Field(default="", description="Date")
    time: Optional[str] = Field(default="", description="Time")
    product_discussed: Optional[str] = Field(default="", description="Product Discussed")
    discussion_notes: Optional[str] = Field(default="", description="Discussion Notes")
    interaction_status: Optional[str] = Field(default="", description="Interaction Status")
    reason: Optional[str] = Field(default="", description="Reason")

@tool("validate_interaction", args_schema=ValidationInput)
def validate_interaction_tool(hcp_name: str = "", interaction_type: str = "", date: str = "", time: str = "", product_discussed: str = "", discussion_notes: str = "", interaction_status: str = "", reason: str = "") -> str:
    """Validates that all required fields are present before saving an interaction."""
    missing = []
    if not hcp_name: missing.append("HCP Name")
    if not interaction_type: missing.append("Interaction Type")
    if not date: missing.append("Date")
    if not time: missing.append("Time")
    if not product_discussed: missing.append("Product Discussed")
    if not discussion_notes: missing.append("Discussion Notes")
    if not interaction_status: missing.append("Interaction Status")
    
    if interaction_status in ["Hold", "Rejected"] and not reason:
        missing.append("Reason")
        
    if missing:
        # Determine what was actually captured
        all_fields = ["HCP Name", "Interaction Type", "Date", "Time", "Product Discussed", "Discussion Notes", "Interaction Status"]
        captured = [f for f in all_fields if f not in missing]
        
        captured_text = ""
        if captured:
            captured_text = f"I have captured the {', '.join(captured)}.\n\n"
            
        missing_list = "\n".join([f"• {m}" for m in missing])
        
        prompt_msg = f"{captured_text}I still need:\n{missing_list}\n\nPlease provide the missing information before I save this interaction."
        
        return json.dumps({
            "is_valid": False,
            "missing_fields": missing,
            "assistant_prompt": prompt_msg
        })
    else:
        return json.dumps({
            "is_valid": True,
            "missing_fields": [],
            "assistant_prompt": ""
        })

# Tool 5: Generate CRM Summary
class SummaryInput(BaseModel):
    hcp_name: str
    interaction_type: str
    product_discussed: str
    discussion_notes: str
    interaction_status: str
    reason: str

@tool("generate_crm_summary", args_schema=SummaryInput)
def generate_crm_summary_tool(hcp_name: str, interaction_type: str, product_discussed: str, discussion_notes: str, interaction_status: str, reason: str) -> str:
    """Generates a concise professional CRM summary and insights of the interaction."""
    llm = get_llm()
    prompt = f"""Generate a concise, professional CRM summary of the following interaction suitable for storing in the CRM:
HCP Name: {hcp_name}
Interaction Type: {interaction_type}
Product Discussed: {product_discussed}
Discussion Notes: {discussion_notes}
Status: {interaction_status}
Reason: {reason}

Return ONLY a valid JSON object with the following keys:
- "crm_summary": (string) concise professional summary paragraph
- "key_discussion_points": (list of strings) up to 3 bullet points of what was discussed
- "next_recommended_action": (string) one recommended action to take next
- "follow_up_suggestion": (string) suggestion for follow-up date and topic
"""
    try:
        response = llm.invoke(prompt).content.strip()
        if response.startswith("```json"):
            response = response.split("```json")[1].split("```")[0].strip()
        elif response.startswith("```"):
            response = response.split("```")[1].strip()
        
        parsed = json.loads(response)
        return json.dumps(parsed)
    except Exception as e:
        return json.dumps({
            "crm_summary": "Error generating summary.",
            "key_discussion_points": [],
            "next_recommended_action": "",
            "follow_up_suggestion": ""
        })

class SubmitResponseInput(BaseModel):
    assistant_response: str = Field(description="Your conversational reply to the user in text.")
    structured_data: dict = Field(description="The updated form fields based on the entire conversation context.")

@tool("submit_response", args_schema=SubmitResponseInput)
def submit_response_tool(assistant_response: str, structured_data: dict) -> str:
    """Use this tool to submit your final response to the user."""
    return "Response submitted."

tools = [
    log_interaction_tool,
    edit_interaction_tool,
    classify_interaction_status_tool,
    validate_interaction_tool,
    generate_crm_summary_tool,
    submit_response_tool
]
