from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.db.database import SessionLocal
from app.services.auth import get_credentials
from app.services.contact_utils import fetch_and_store_contacts
from app.models.contact import Contact
from app.schemas.contact import ContactSchema

router = APIRouter(prefix="", tags=["Contacts"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/sync-contacts")
def sync_contacts(db: Session = Depends(get_db)):
    creds = get_credentials()
    if not creds:
        raise HTTPException(401, "Authentication required")
    result = fetch_and_store_contacts(creds, db)
    return {"status": "ok", **result}

@router.get("/contacts", response_model=List[ContactSchema])
def get_contacts(db: Session = Depends(get_db)):
    return db.query(Contact).all()
