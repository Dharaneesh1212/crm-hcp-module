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

from routers import dashboard, import_api, interactions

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

app.include_router(dashboard.router)
app.include_router(import_api.router)
app.include_router(interactions.router)

@app.post("/api/chat")
async def chat_with_agent(request: schemas.ChatRequest):
    try:
        inputs = {
            "messages": [HumanMessage(content=request.message)],
            "form_state": request.current_form_state
        }
        config = {"configurable": {"thread_id": request.thread_id or "default_thread"}}
        result = agent_executor.invoke(inputs, config=config)
        last_message = result["messages"][-1]
        
        # Parse the structured response
        assistant_response = "I could not generate a response."
        structured_data = request.current_form_state
        
        if hasattr(last_message, "tool_calls") and last_message.tool_calls:
            for tc in last_message.tool_calls:
                if tc["name"] == "submit_response":
                    assistant_response = tc["args"].get("assistant_response", assistant_response)
                    structured_data = tc["args"].get("structured_data", structured_data)
                    break
        else:
            # Fallback in case it outputs raw text
            assistant_response = last_message.content
            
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

