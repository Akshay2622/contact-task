from apscheduler.schedulers.background import BackgroundScheduler
import atexit
from app.services.auth import get_credentials
from app.services.contact_utils import fetch_and_store_contacts
from app.db.database import SessionLocal

def scheduled_sync():
    creds = get_credentials()
    if creds:
        db = SessionLocal()
        try:
            result = fetch_and_store_contacts(creds, db)
            print("Scheduled sync:", result)
        finally:
            db.close()

def start_scheduler():
    scheduler = BackgroundScheduler()
    scheduler.add_job(scheduled_sync, "interval", minutes=1)
    scheduler.start()
    atexit.register(lambda: scheduler.shutdown())
