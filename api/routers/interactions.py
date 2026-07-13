from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import List, Optional
from database import get_db
import models
import schemas
from tools import log_interaction_tool

router = APIRouter(prefix="/api/interactions", tags=["Interactions"])

@router.get("")
def get_interactions(
    search: Optional[str] = None,
    status: Optional[str] = None,
    hcp_name: Optional[str] = None,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1),
    db: Session = Depends(get_db)
):
    query = db.query(models.Interaction)
    
    if search:
        query = query.filter(
            or_(
                models.Interaction.hcp_name.ilike(f"%{search}%"),
                models.Interaction.product_discussed.ilike(f"%{search}%")
            )
        )
    if status:
        query = query.filter(models.Interaction.interaction_status == status)
    if hcp_name:
        query = query.filter(models.Interaction.hcp_name.ilike(f"%{hcp_name}%"))
        
    total = query.count()
    
    interactions = query.order_by(models.Interaction.created_at.desc()).offset((page - 1) * limit).limit(limit).all()
    
    return {
        "total": total,
        "page": page,
        "limit": limit,
        "data": interactions
    }

@router.post("/check-duplicate")
def check_duplicate(interaction: schemas.InteractionCreate, db: Session = Depends(get_db)):
    # Simple duplicate detection based on HCP Name and Date
    duplicate = db.query(models.Interaction).filter(
        models.Interaction.hcp_name == interaction.hcp_name,
        models.Interaction.date == interaction.date
    ).first()
    
    if duplicate:
        return {"is_duplicate": True, "duplicate_id": duplicate.id}
    return {"is_duplicate": False}

@router.post("")
def create_interaction(interaction: schemas.InteractionCreate, db: Session = Depends(get_db)):
    try:
        new_interaction = models.Interaction(
            hcp_name=interaction.hcp_name or "",
            interaction_type=interaction.interaction_type or "",
            date=interaction.date or "",
            time=interaction.time or "",
            product_discussed=interaction.product_discussed or "",
            discussion_notes=interaction.discussion_notes or "",
            interaction_status=interaction.interaction_status or "",
            reason=interaction.reason or "",
            follow_up=interaction.follow_up or "",
            crm_summary=getattr(interaction, "crm_summary", "") or "",
            summary=getattr(interaction, "crm_summary", "") or "",
            extracted_entities={}
        )
        db.add(new_interaction)
        db.commit()
        db.refresh(new_interaction)
        return new_interaction
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

@router.put("/{interaction_id}")
def update_interaction(interaction_id: int, interaction: schemas.InteractionUpdate, db: Session = Depends(get_db)):
    db_interaction = db.query(models.Interaction).filter(models.Interaction.id == interaction_id).first()
    if not db_interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
        
    update_data = interaction.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_interaction, key, value)
        
    db.commit()
    db.refresh(db_interaction)
    return db_interaction

@router.delete("/{interaction_id}")
def delete_interaction(interaction_id: int, db: Session = Depends(get_db)):
    db_interaction = db.query(models.Interaction).filter(models.Interaction.id == interaction_id).first()
    if not db_interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
        
    db.delete(db_interaction)
    db.commit()
    return {"message": "Interaction deleted"}
