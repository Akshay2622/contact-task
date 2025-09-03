import os
from dotenv import load_dotenv

load_dotenv()

SCOPES = ["https://www.googleapis.com/auth/contacts.readonly"]
TOKEN_FILE = "token.json"

CLIENT_CONFIG = {
    "web": {
        "client_id": os.getenv("client_id"),
        "client_secret": os.getenv("client_secret"),
        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
        "token_uri": "https://oauth2.googleapis.com/token",
    }
}
