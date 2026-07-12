import os
import json
import logging
from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel
from database import engine, Base, get_db
import models
import schemas
from agent import agent_executor
from langchain_core.messages import HumanMessage
import groq

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="CRM HCP Module API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/api/chat")
async def chat_with_agent(request: schemas.ChatRequest):
    try:
        inputs = {
            "messages": [HumanMessage(content=request.message)],
            "form_state": request.current_form_state
        }
        result = agent_executor.invoke(inputs)
        last_message = result["messages"][-1]
        
        # Parse the JSON response
        content = last_message.content.strip()
        if content.startswith("```json"):
            content = content.split("```json")[1].split("```")[0].strip()
        elif content.startswith("```"):
            content = content.split("```")[1].strip()
            
        try:
            parsed = json.loads(content)
            assistant_response = parsed.get("assistant_response", "I could not generate a response.")
            structured_data = parsed.get("structured_data", request.current_form_state)
        except Exception as e:
            assistant_response = content
            structured_data = request.current_form_state
            
        return {
            "assistant_response": assistant_response,
            "structured_data": structured_data
        }
    except groq.RateLimitError as e:
        logger.error(f"Groq Rate Limit Error: {str(e)}")
        return JSONResponse(
            status_code=429,
            content={
                "success": False,
                "error": "Groq rate limit exceeded. Please wait a few minutes and try again."
            }
        )
    except groq.APIError as e:
        logger.error(f"Groq API Error: {str(e)}")
        return JSONResponse(
            status_code=502,
            content={
                "success": False,
                "error": "AI service is temporarily unavailable. Please try again later."
            }
        )
    except Exception as e:
        import traceback
        logger.error(f"Unexpected Error: {str(e)}\n{traceback.format_exc()}")
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": "An unexpected error occurred. Please try again."
            }
        )

@app.post("/api/interactions", response_model=schemas.InteractionResponse)
def create_interaction_api(interaction: schemas.InteractionCreate, db: Session = Depends(get_db)):
    from tools import log_interaction_tool
    try:
        result = log_interaction_tool.invoke({
            "hcp_name": interaction.hcp_name,
            "interaction_type": interaction.interaction_type,
            "date": interaction.date,
            "time": interaction.time,
            "product_discussed": interaction.product_discussed,
            "discussion_notes": interaction.discussion_notes,
            "interaction_status": interaction.interaction_status,
            "reason": interaction.reason
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Tool error: {str(e)}")
    
    db_interaction = db.query(models.Interaction).order_by(models.Interaction.id.desc()).first()
    if not db_interaction:
        raise HTTPException(status_code=500, detail="Failed to save interaction")
    
    return db_interaction

@app.get("/api/interactions")
def get_interactions(db: Session = Depends(get_db)):
    return db.query(models.Interaction).order_by(models.Interaction.created_at.desc()).all()
