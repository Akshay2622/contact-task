import os
from google_auth_oauthlib.flow import Flow
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from app.core.config import CLIENT_CONFIG, SCOPES, TOKEN_FILE

flow = Flow.from_client_config(
    CLIENT_CONFIG,
    scopes=SCOPES,
    redirect_uri="http://localhost:8000/oauth2callback"
)

def get_credentials():
    """Return valid credentials, refresh if expired, else None."""
    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
        if creds and creds.valid:
            return creds
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
            with open(TOKEN_FILE, "w") as token:
                token.write(creds.to_json())
            return creds
    return None
