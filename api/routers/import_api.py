import json
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from database import get_db
import pandas as pd
from io import BytesIO
from docx import Document
from agent import llm

router = APIRouter(prefix="/api/import", tags=["Import"])

def extract_interactions_from_text(text: str):
    prompt = f"""
    You are an AI assistant. I have some text from a document containing HCP interactions.
    Extract the interactions and return them as a JSON list of objects.
    Each object MUST have these keys: hcp_name, interaction_type, date, time, product_discussed, discussion_notes, interaction_status, reason, follow_up.
    Text: {text}
    
    Return ONLY a valid JSON array of objects.
    """
    try:
        response = llm.invoke(prompt).content.strip()
        if response.startswith("```json"):
            response = response.split("```json")[1].split("```")[0].strip()
        elif response.startswith("```"):
            response = response.split("```")[1].strip()
        return json.loads(response)
    except Exception as e:
        return []

@router.post("/")
async def upload_file(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file uploaded.")
        
    extracted_data = []
    contents = await file.read()
    
    if file.filename.endswith(".csv"):
        df = pd.read_csv(BytesIO(contents))
        text = df.to_string()
        extracted_data = extract_interactions_from_text(text)
    elif file.filename.endswith(".xlsx"):
        df = pd.read_excel(BytesIO(contents))
        text = df.to_string()
        extracted_data = extract_interactions_from_text(text)
    elif file.filename.endswith(".docx"):
        doc = Document(BytesIO(contents))
        text = "\\n".join([p.text for p in doc.paragraphs])
        extracted_data = extract_interactions_from_text(text)
    else:
        raise HTTPException(status_code=400, detail="Unsupported file format.")
        
    return {"data": extracted_data}
