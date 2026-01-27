import hashlib
import base64
from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.api.deps import DBSession, CurrentUser
from app.models import PublicKey
from app.schemas import PublicKeyCreate, PublicKeyResponse

router = APIRouter(prefix="/public-keys", tags=["Public Keys"])


def calculate_fingerprint(key_content: str) -> str:
    """Calculate SSH key fingerprint."""
    try:
        # Extract the key part (base64 encoded)
        parts = key_content.strip().split()
        if len(parts) >= 2:
            key_data = base64.b64decode(parts[1])
            fingerprint = hashlib.sha256(key_data).digest()
            return "SHA256:" + base64.b64encode(fingerprint).decode().rstrip("=")
    except Exception:
        pass
    # Fallback to simple hash
    return "MD5:" + hashlib.md5(key_content.encode()).hexdigest()


@router.get("/", response_model=list[PublicKeyResponse])
async def list_my_keys(db: DBSession, current_user: CurrentUser):
    """List current user's public keys."""
    result = await db.execute(
        select(PublicKey).where(PublicKey.user_id == current_user.id)
    )
    return result.scalars().all()


@router.post("/", response_model=PublicKeyResponse, status_code=status.HTTP_201_CREATED)
async def add_public_key(key_data: PublicKeyCreate, db: DBSession, current_user: CurrentUser):
    """Add a new public key."""
    fingerprint = calculate_fingerprint(key_data.key_content)

    # Check for duplicate key
    result = await db.execute(
        select(PublicKey).where(
            PublicKey.user_id == current_user.id,
            PublicKey.fingerprint == fingerprint,
        )
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This key already exists",
        )

    public_key = PublicKey(
        user_id=current_user.id,
        name=key_data.name,
        key_content=key_data.key_content.strip(),
        fingerprint=fingerprint,
    )
    db.add(public_key)
    await db.commit()
    await db.refresh(public_key)

    return public_key


@router.get("/{key_id}", response_model=PublicKeyResponse)
async def get_public_key(key_id: int, db: DBSession, current_user: CurrentUser):
    """Get a specific public key."""
    result = await db.execute(
        select(PublicKey).where(
            PublicKey.id == key_id,
            PublicKey.user_id == current_user.id,
        )
    )
    key = result.scalar_one_or_none()
    if not key:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Key not found")
    return key


@router.delete("/{key_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_public_key(key_id: int, db: DBSession, current_user: CurrentUser):
    """Delete a public key."""
    result = await db.execute(
        select(PublicKey).where(
            PublicKey.id == key_id,
            PublicKey.user_id == current_user.id,
        )
    )
    key = result.scalar_one_or_none()
    if not key:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Key not found")

    await db.delete(key)
    await db.commit()
