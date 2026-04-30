from sqlalchemy import Column, Integer, String, Date, Text, DateTime, JSON
from sqlalchemy.sql import func
from database import Base
import datetime

class Interaction(Base):
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)
    hcp_name = Column(String)
    date = Column(Date, default=datetime.date.today)
    product_discussed = Column(String)
    sentiment = Column(String)  # "Positive", "Neutral", "Negative"
    interaction_type = Column(String)  # "In-Person", "Virtual", "Phone"
    materials_shared = Column(JSON)  # list of strings
    notes = Column(Text)
    status = Column(String, default="Draft")  # "Draft", "Logged", "Updated"
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())
