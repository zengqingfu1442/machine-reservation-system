from datetime import timedelta
from fastapi import APIRouter, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from typing import Annotated
from fastapi import Depends

from app.api.deps import DBSession, CurrentUser
from app.models import User, UserRole
from app.schemas import UserCreate, UserResponse, Token, FeishuAuthURL, FeishuCallback
from app.core.security import verify_password, get_password_hash, create_access_token
from app.core.config import settings
from app.services import feishu_service

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate, db: DBSession):
    """Register a new user."""
    # Check if username exists
    result = await db.execute(select(User).where(User.username == user_data.username))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered",
        )

    # Check if email exists
    result = await db.execute(select(User).where(User.email == user_data.email))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )

    # Create user
    user = User(
        username=user_data.username,
        email=user_data.email,
        password_hash=get_password_hash(user_data.password),
        role=UserRole.USER,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)

    return user


@router.post("/login", response_model=Token)
async def login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: DBSession,
):
    """Login and get access token."""
    result = await db.execute(select(User).where(User.username == form_data.username))
    user = result.scalar_one_or_none()

    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is disabled",
        )

    access_token = create_access_token(
        data={"sub": str(user.id), "username": user.username, "role": user.role.value},
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
    )

    return Token(access_token=access_token)


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: CurrentUser):
    """Get current user information."""
    return current_user


@router.get("/feishu/authorize", response_model=FeishuAuthURL)
async def feishu_authorize():
    """Get Feishu OAuth authorization URL."""
    if not settings.FEISHU_APP_ID:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Feishu OAuth not configured",
        )
    auth_url = feishu_service.get_authorization_url()
    return FeishuAuthURL(auth_url=auth_url)


@router.post("/feishu/callback", response_model=Token)
async def feishu_callback(callback_data: FeishuCallback, db: DBSession):
    """Handle Feishu OAuth callback."""
    try:
        feishu_user = await feishu_service.authenticate(callback_data.code)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Feishu authentication failed: {str(e)}",
        )

    feishu_id = feishu_user["feishu_id"]

    # Check if user with this Feishu ID exists
    result = await db.execute(select(User).where(User.feishu_id == feishu_id))
    user = result.scalar_one_or_none()

    if not user:
        # Check if user with this email exists (link accounts)
        if feishu_user.get("email"):
            result = await db.execute(select(User).where(User.email == feishu_user["email"]))
            user = result.scalar_one_or_none()

            if user:
                # Link Feishu account
                user.feishu_id = feishu_id
                await db.commit()
            else:
                # Create new user
                username = feishu_user.get("name") or f"feishu_{feishu_id[:8]}"
                # Ensure unique username
                base_username = username
                counter = 1
                while True:
                    result = await db.execute(select(User).where(User.username == username))
                    if not result.scalar_one_or_none():
                        break
                    username = f"{base_username}_{counter}"
                    counter += 1

                # Use a truncated feishu_id for the stored password input to
                # avoid bcrypt's 72-byte limit. The feishu_id is only used as a
                # placeholder password for OAuth-created accounts.
                truncated_pw = feishu_id[:72]
                user = User(
                    username=username,
                    email=feishu_user.get("email") or f"{feishu_id}@feishu.local",
                    password_hash=get_password_hash(truncated_pw),
                    feishu_id=feishu_id,
                    role=UserRole.USER,
                )
                db.add(user)
                await db.commit()
                await db.refresh(user)
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email not provided by Feishu",
            )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is disabled",
        )

    access_token = create_access_token(
        data={"sub": str(user.id), "username": user.username, "role": user.role.value},
    )

    return Token(access_token=access_token)
