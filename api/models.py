from sqlalchemy import Column, Integer, String, Text, DateTime, JSON
from sqlalchemy.sql import func
from database import Base

class Interaction(Base):
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)
    hcp_name = Column(String, index=True, nullable=True)
    interaction_type = Column(String, nullable=True)
    date = Column(String, nullable=True)
    time = Column(String, nullable=True)
    product_discussed = Column(String, nullable=True)
    discussion_notes = Column(Text, nullable=True)
    interaction_status = Column(String, nullable=True)
    reason = Column(Text, nullable=True)
    follow_up = Column(String, nullable=True)
    summary = Column(Text, nullable=True)
    crm_summary = Column(Text, nullable=True)
    extracted_entities = Column(JSON, nullable=True)
    key_discussion_points = Column(JSON, nullable=True)
    next_recommended_action = Column(Text, nullable=True)
    follow_up_suggestion = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
