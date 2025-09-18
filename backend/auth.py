import bcrypt
import uuid
from sqlalchemy.orm import Session
from database import User, generate_referral_code

def hash_password(password: str) -> str:
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')

def verify_password(password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8'))

def create_user(db: Session, email: str, password: str) -> User:
    hashed_password = hash_password(password)
    referral_code = generate_referral_code()
    
    user = User(
        email=email,
        password_hash=hashed_password,
        referral_code=referral_code
    )
    
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def authenticate_user(db: Session, email: str, password: str) -> User:
    user = db.query(User).filter(User.email == email).first()
    if not user or not verify_password(password, user.password_hash):
        return None
    return user

def generate_token() -> str:
    return str(uuid.uuid4())
