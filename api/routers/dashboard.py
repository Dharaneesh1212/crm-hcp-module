from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime
from typing import List, Dict, Any

from database import get_db
from models import Interaction

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])

@router.get("/")
def get_dashboard_metrics(db: Session = Depends(get_db)):
    total = db.query(Interaction).count()
    confirmed = db.query(Interaction).filter(Interaction.interaction_status == "Confirmed").count()
    hold = db.query(Interaction).filter(Interaction.interaction_status == "Hold").count()
    rejected = db.query(Interaction).filter(Interaction.interaction_status == "Rejected").count()
    
    current_date = datetime.now().strftime("%Y-%m-%d")
    upcoming = db.query(Interaction).filter(Interaction.follow_up > current_date).count()
    overdue = db.query(Interaction).filter(
        Interaction.follow_up != "",
        Interaction.follow_up < current_date
    ).count()

    # Interactions over time (last 7 days or all time grouped by date)
    chart_data = db.query(Interaction.date, func.count(Interaction.id)).group_by(Interaction.date).order_by(Interaction.date).all()
    chart = [{"date": d, "count": c} for d, c in chart_data if d]

    return {
        "total": total,
        "confirmed": confirmed,
        "hold": hold,
        "rejected": rejected,
        "upcoming": upcoming,
        "overdue": overdue,
        "chartData": chart
    }
