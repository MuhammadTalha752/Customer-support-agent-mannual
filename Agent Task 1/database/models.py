from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import declarative_base
from datetime import datetime
 
Base = declarative_base()
 
 
class Complaint(Base):
    __tablename__ = "complaints"
 
    id = Column(Integer, primary_key=True, autoincrement=True)
    complaint_number = Column(String, unique=True, nullable=False, index=True)
    user_id = Column(String, nullable=False, index=True)
    description = Column(String, nullable=False)
    status = Column(String, nullable=False, default="open")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)