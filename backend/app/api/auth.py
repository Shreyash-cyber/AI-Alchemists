from fastapi import APIRouter, HTTPException, status, Depends
from datetime import timedelta
from models.user import UserLogin, Token, User
from core.auth import create_access_token, verify_token, DEMO_USERS, get_current_user
from core.config import settings

router = APIRouter()


@router.post("/login", response_model=Token)
async def login(user_credentials: UserLogin):
    """Authenticate user and return JWT token"""
    
    username = user_credentials.username
    password = user_credentials.password
    
    # Handle demo login with flexible credentials
    if user_credentials.demo or (username == "demo_user" and password == "demo_pass"):
        username = "demo_user"
        user_data = DEMO_USERS.get("demo_user", {"user_id": 1, "role": "admin"})
    elif username in DEMO_USERS:
        # Check password for regular demo users
        user_data = DEMO_USERS[username]
        if user_data["password"] != password:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials"
            )
    else:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    # Create access token
    access_token_expires = timedelta(minutes=settings.access_token_expire_minutes)
    access_token = create_access_token(
        data={"sub": username, "user_id": user_data["user_id"]},
        expires_delta=access_token_expires
    )
    
    # Create user object
    user = User(
        id=user_data["user_id"],
        username=username,
        email=f"{username}@ai-alchemist.com",
        role=user_data["role"],
        is_active=True,
        created_at="2024-01-01T00:00:00Z",
        last_login="2024-01-01T00:00:00Z"
    )
    
    return Token(
        access_token=access_token,
        token_type="bearer",
        user=user
    )


@router.get("/verify")
async def verify_token_endpoint(current_user: dict = Depends(get_current_user)):
    """Verify JWT token and return user info"""
    return {
        "valid": True,
        "user": current_user,
        "message": "Token is valid"
    }


@router.post("/logout")
async def logout():
    """Logout user (client should discard token)"""
    return {"message": "Successfully logged out"}
