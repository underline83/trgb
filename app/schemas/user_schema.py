from pydantic import BaseModel
from typing import Optional


class LoginRequest(BaseModel):
    username: str
    password: str


class VerificaPinRequest(BaseModel):
    pin: str


class AccessoQRequest(BaseModel):
    token: str  # il segreto del link usa-e-getta di Q (connettore, accesso_browser)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    display_name: Optional[str] = None
    # Dimessi (mig 267): "pieno" | "solo_buste" (solo le proprie buste paga, fino a accesso_fino)
    accesso: Optional[str] = None
    accesso_fino: Optional[str] = None


class UserTile(BaseModel):
    username: str
    display_name: str
    role: str
    pin_len: Optional[int] = None  # cifre del PIN, per il tastierino di login
