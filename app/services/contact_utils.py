from typing import Dict, Any
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from sqlalchemy.orm import Session
from app.models.contact import Contact
from app.models.sync_state import SyncState

PERSON_FIELDS = "names,emailAddresses,phoneNumbers,metadata"


def _extract(person: Dict[str, Any]) -> Dict[str, str | None]:
    """Extracts relevant fields from a Google People API person object."""
    names = person.get("names", []) or [{}]
    emails = person.get("emailAddresses", []) or [{}]
    phones = person.get("phoneNumbers", []) or [{}]

    return {
        "resource_name": person.get("resourceName", ""),
        "name": names[0].get("displayName"),
        "email": emails[0].get("value"),
        "phone": phones[0].get("value"),
        "deleted": bool((person.get("metadata") or {}).get("deleted")),
    }


def _upsert_contact(db: Session, data: Dict[str, Any]) -> None:
    """Insert or update a contact in the database."""
    existing = db.query(Contact).filter_by(resource_name=data["resource_name"]).first()
    if existing:
        existing.name = data["name"]
        existing.email = data["email"]
        existing.phone = data["phone"]
    else:
        db.add(
            Contact(
                resource_name=data["resource_name"],
                name=data["name"],
                email=data["email"],
                phone=data["phone"],
            )
        )


def _full_sync(service, db: Session):
    """Perform a full sync with Google People API (no syncToken)."""
    inserted_or_updated, deleted, seen = 0, 0, 0
    req = {
        "resourceName": "people/me",
        "pageSize": 1000,
        "personFields": PERSON_FIELDS,
        "requestSyncToken": True,
    }
    next_page = None

    while True:
        if next_page:
            req["pageToken"] = next_page
        resp = service.people().connections().list(**req).execute()

        for person in resp.get("connections", []):
            data = _extract(person)
            seen += 1
            if data["deleted"]:
                db.query(Contact).filter_by(resource_name=data["resource_name"]).delete()
                deleted += 1
            else:
                _upsert_contact(db, data)
                inserted_or_updated += 1

        next_page = resp.get("nextPageToken")
        if not next_page:
            new_token = resp.get("nextSyncToken")
            state = db.query(SyncState).first()
            if state:
                state.sync_token = new_token
            else:
                db.add(SyncState(sync_token=new_token))
            db.commit()
            break

    return {
        "inserted_or_updated": inserted_or_updated,
        "deleted": deleted,
        "seen": seen,
        "full_sync": True,
    }


def _incremental_sync(service, db: Session, sync_token: str):
    """Perform an incremental sync using an existing syncToken."""
    inserted_or_updated, deleted, seen = 0, 0, 0
    req = {
        "resourceName": "people/me",
        "pageSize": 1000,
        "personFields": PERSON_FIELDS,
        "syncToken": sync_token,
    }
    next_page = None

    while True:
        if next_page:
            req["pageToken"] = next_page
        resp = service.people().connections().list(**req).execute()

        for person in resp.get("connections", []):
            data = _extract(person)
            seen += 1
            if data["deleted"]:
                db.query(Contact).filter_by(resource_name=data["resource_name"]).delete()
                deleted += 1
            else:
                _upsert_contact(db, data)
                inserted_or_updated += 1

        next_page = resp.get("nextPageToken")
        if not next_page:
            new_token = resp.get("nextSyncToken")
            state = db.query(SyncState).first()
            if state:
                state.sync_token = new_token
            else:
                db.add(SyncState(sync_token=new_token))
            db.commit()
            break

    return {
        "inserted_or_updated": inserted_or_updated,
        "deleted": deleted,
        "seen": seen,
        "full_sync": False,
    }


def fetch_and_store_contacts(creds, db: Session):
    """
    Fetch Google Contacts and store them in the database.
    Uses incremental sync if a syncToken is available, otherwise full sync.
    """
    service = build("people", "v1", credentials=creds)
    state = db.query(SyncState).first()
    token = state.sync_token if state and state.sync_token else None

    try:
        if token:
            return _incremental_sync(service, db, token)
        else:
            return _full_sync(service, db)
    except HttpError as e:
        # Token expired → fall back to full sync
        if e.resp.status in (400, 410):
            if state:
                state.sync_token = None
                db.commit()
            return _full_sync(service, db)
        raise
