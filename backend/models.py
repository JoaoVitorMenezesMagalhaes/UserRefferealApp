from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    referral_code: Optional[str] = None

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    email: str
    referral_code: str
    referral_count: int
    created_at: datetime

class ReferralCreate(BaseModel):
    referred_email: EmailStr

class ReferralResponse(BaseModel):
    id: int
    referrer_id: int
    referred_email: str
    timestamp: datetime

class TokenResponse(BaseModel):
    token: str
    user: UserResponse
