from fastapi import FastAPI, Depends, HTTPException, status, Header
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from database import get_db, create_tables, User, Referral
from models import UserCreate, UserLogin, UserResponse, ReferralCreate, ReferralResponse, TokenResponse
from auth import create_user, authenticate_user, generate_token
from typing import List, Optional

app = FastAPI(title="Referral API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create tables on startup
create_tables()

# Simple in-memory token storage (in production, use Redis or database)
token_storage = {}

def get_token(authorization: Optional[str] = Header(None)):
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authorization header missing"
        )
    
    # Extract token from "Bearer <token>" format
    try:
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication scheme"
            )
        return token
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization header format"
        )

def get_current_user(token: str = Depends(get_token), db: Session = Depends(get_db)):
    if token not in token_storage:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )
    user_id = token_storage[token]
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    return user

@app.post("/signup", response_model=TokenResponse)
async def signup(user_data: UserCreate, db: Session = Depends(get_db)):
    # Check if user already exists
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Validate referral code if provided
    referrer_id = None
    if user_data.referral_code:
        referrer = db.query(User).filter(User.referral_code == user_data.referral_code).first()
        if not referrer:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid referral code"
            )
        referrer_id = referrer.id
    
    # Create new user
    user = create_user(db, user_data.email, user_data.password)
    
    # If referral code was provided, create a referral record
    if referrer_id:
        referral = Referral(
            referrer_id=referrer_id,
            referred_email=user.email
        )
        db.add(referral)
        db.commit()
    
    # Generate token
    token = generate_token()
    token_storage[token] = user.id
    
    # Get referral count
    referral_count = db.query(Referral).filter(Referral.referrer_id == user.id).count()
    
    return TokenResponse(
        token=token,
        user=UserResponse(
            id=user.id,
            email=user.email,
            referral_code=user.referral_code,
            referral_count=referral_count,
            created_at=user.created_at
        )
    )

@app.post("/login", response_model=TokenResponse)
async def login(user_data: UserLogin, db: Session = Depends(get_db)):
    user = authenticate_user(db, user_data.email, user_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    # Generate token
    token = generate_token()
    token_storage[token] = user.id
    
    # Get referral count
    referral_count = db.query(Referral).filter(Referral.referrer_id == user.id).count()
    
    return TokenResponse(
        token=token,
        user=UserResponse(
            id=user.id,
            email=user.email,
            referral_code=user.referral_code,
            referral_count=referral_count,
            created_at=user.created_at
        )
    )

@app.get("/user", response_model=UserResponse)
async def get_user(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    referral_count = db.query(Referral).filter(Referral.referrer_id == current_user.id).count()
    
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        referral_code=current_user.referral_code,
        referral_count=referral_count,
        created_at=current_user.created_at
    )

@app.post("/referral", response_model=ReferralResponse)
async def create_referral(
    referral_data: ReferralCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Check if email is already referred
    existing_referral = db.query(Referral).filter(
        Referral.referrer_id == current_user.id,
        Referral.referred_email == referral_data.referred_email
    ).first()
    
    if existing_referral:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already referred"
        )
    
    # Create referral
    referral = Referral(
        referrer_id=current_user.id,
        referred_email=referral_data.referred_email
    )
    
    db.add(referral)
    db.commit()
    db.refresh(referral)
    
    return ReferralResponse(
        id=referral.id,
        referrer_id=referral.referrer_id,
        referred_email=referral.referred_email,
        timestamp=referral.timestamp
    )

@app.get("/referrals", response_model=List[ReferralResponse])
async def get_referrals(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    referrals = db.query(Referral).filter(Referral.referrer_id == current_user.id).all()
    
    return [
        ReferralResponse(
            id=ref.id,
            referrer_id=ref.referrer_id,
            referred_email=ref.referred_email,
            timestamp=ref.timestamp
        )
        for ref in referrals
    ]

@app.get("/")
async def root():
    return {"message": "Referral API is running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
