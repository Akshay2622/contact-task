from fastapi import FastAPI
from app.db.database import Base, engine
from app.api import routes_auth, routes_contacts
from app.utils.scheduler import start_scheduler

app = FastAPI()

# Create tables
Base.metadata.create_all(bind=engine)

# Routers
app.include_router(routes_auth.router)
app.include_router(routes_contacts.router)

# Background sync
start_scheduler()
