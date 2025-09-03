from sqlalchemy import Column, Integer, String
from app.db.database import Base

class SyncState(Base):
    __tablename__ = "sync_state"

    id = Column(Integer, primary_key=True, index=True)
    sync_token = Column(String, nullable=True)
