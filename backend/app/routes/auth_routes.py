from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app import models
from app.schema import UserCreate,UserLogin
from app.auth import hash_password,verify_password,create_access_token
from fastapi.security import HTTPBearer,HTTPAuthorizationCredentials
from app.auth import decode_access_token

router=APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

security=HTTPBearer()

def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/register")
def register_user(user:UserCreate,db:Session=Depends(get_db)):
    existing_user=db.query(models.User).filter(models.User.email==user.email).first()
    if existing_user:
        raise HTTPException(status_code=400,detail="Email already registered")
    new_user=models.User(
        full_name=user.full_name,
        email=user.email,
        mobile=user.mobile,
        password=hash_password(user.password),
        role=user.role
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return{
        "message":"User registered successfully",
        "user_id":new_user.id,
        "role":new_user.role
    }

@router.post("/login")
def login_user(user:UserLogin,db:Session=Depends(get_db)):
    db_user=db.query(models.User).filter(models.User.email==user.email).first()
    if not db_user:
        raise HTTPException(status_code=404,detail="User not found")
    if not verify_password(user.password,db_user.password):
        raise HTTPException(status_code=401,detail="Invalid password")
    
    token=create_access_token({
        "user_id":db_user.id,
        "email":db_user.email,
        "role":db_user.role

    })
    return{
        "message":"Login successful",
        "access_token":token,
        "token_type":"bearer",
        "role":db_user.role
    }


@router.get("/me")
def get_current_user(
    credentials:HTTPAuthorizationCredentials=Depends(security),
    db:Session=Depends(get_db)
):
    token=credentials.credentials
    payload=decode_access_token(token)
    if payload is None:
        raise HTTPException(status_code=401,detail="Invalid or expired token")
    user_id=payload.get("user_id")
    user=db.query(models.User).filter(models.User.id==user_id).first()
    if not user:
        raise HTTPException(status_code=404,detail="User not found")
    return{
        "id":user.id,
        "full_name":user.full_name,
        "email":user.email,
        "mobile":user.mobile,
        "role":user.role,
        "is_active":user.is_active
    }