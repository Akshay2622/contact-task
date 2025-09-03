from fastapi import APIRouter, HTTPException, Request
from app.services.auth import flow

router = APIRouter(prefix="", tags=["Auth"])

@router.get("/login")
def login_url():
    authorization_url, _ = flow.authorization_url(
        prompt="consent",
        access_type="offline",
        include_granted_scopes=False,
    )
    return {"auth_url": authorization_url}

@router.get("/oauth2callback")
def oauth2callback(request: Request):
    code = request.query_params.get("code")
    if not code:
        raise HTTPException(400, "Missing code")
    flow.fetch_token(code=code)
    creds = flow.credentials
    with open("token.json", "w") as token:
        token.write(creds.to_json())
    return {"message": "Authentication successful!"}
