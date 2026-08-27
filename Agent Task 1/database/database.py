import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import random
import string
from datetime import datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

from config import DATABASE_URL
from database.models import Base, Complaint

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def init_db():
    """Create all tables if they don't exist yet."""
    Base.metadata.create_all(bind=engine)


def get_session() -> Session:
    return SessionLocal()


def _generate_complaint_number() -> str:
    suffix = "".join(random.choices(string.digits, k=6))
    return f"SNP-{suffix}"


def create_complaint(user_id: str, description: str) -> Complaint:
    db = get_session()
    try:
        number = _generate_complaint_number()
        # ensure uniqueness (very low collision odds, but check anyway)
        while db.query(Complaint).filter_by(complaint_number=number).first():
            number = _generate_complaint_number()

        complaint = Complaint(
            complaint_number=number,
            user_id=user_id,
            description=description,
            status="open",
        )
        db.add(complaint)
        db.commit()
        db.refresh(complaint)
        return complaint
    finally:
        db.close()


def get_complaint_by_number(complaint_number: str) -> Complaint | None:
    db = get_session()
    try:
        return db.query(Complaint).filter_by(complaint_number=complaint_number).first()
    finally:
        db.close()


def update_complaint_status(complaint_number: str, new_status: str) -> Complaint | None:
    db = get_session()
    try:
        complaint = db.query(Complaint).filter_by(complaint_number=complaint_number).first()
        if not complaint:
            return None
        complaint.status = new_status
        complaint.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(complaint)
        return complaint
    finally:
        db.close()


def append_complaint_description(complaint_number: str, additional_details: str) -> Complaint | None:
    """Adds more detail to an existing complaint's description instead of
    creating a duplicate complaint."""
    db = get_session()
    try:
        complaint = db.query(Complaint).filter_by(complaint_number=complaint_number).first()
        if not complaint:
            return None
        timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
        complaint.description = f"{complaint.description}\n\n[Update {timestamp}]: {additional_details}"
        complaint.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(complaint)
        return complaint
    finally:
        db.close()


def list_complaints_by_user(user_id: str) -> list[Complaint]:
    db = get_session()
    try:
        return db.query(Complaint).filter_by(user_id=user_id).all()
    finally:
        db.close()