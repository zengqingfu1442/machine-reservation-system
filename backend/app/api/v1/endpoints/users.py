from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.api.deps import DBSession, CurrentUser, AdminUser
from app.models import User, UserRole
from app.schemas import UserResponse, UserUpdate, UserWithAssignments
from app.core.security import get_password_hash

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/", response_model=list[UserResponse])
async def list_users(db: DBSession, admin: AdminUser, skip: int = 0, limit: int = 100):
    """List all users (Admin only)."""
    result = await db.execute(select(User).offset(skip).limit(limit))
    return result.scalars().all()


@router.get("/me", response_model=UserWithAssignments)
async def get_my_profile(db: DBSession, current_user: CurrentUser):
    """Get current user's profile with assignments."""
    result = await db.execute(
        select(User)
        .options(selectinload(User.assignments))
        .where(User.id == current_user.id)
    )
    return result.scalar_one()


@router.get("/{user_id}", response_model=UserWithAssignments)
async def get_user(user_id: int, db: DBSession, admin: AdminUser):
    """Get a specific user (Admin only)."""
    result = await db.execute(
        select(User)
        .options(selectinload(User.assignments))
        .where(User.id == user_id)
    )
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


@router.patch("/{user_id}", response_model=UserResponse)
async def update_user(user_id: int, user_data: UserUpdate, db: DBSession, admin: AdminUser):
    """Update a user (Admin only)."""
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    update_data = user_data.model_dump(exclude_unset=True)

    if "password" in update_data:
        update_data["password_hash"] = get_password_hash(update_data.pop("password"))

    for field, value in update_data.items():
        setattr(user, field, value)

    await db.commit()
    await db.refresh(user)
    return user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(user_id: int, db: DBSession, admin: AdminUser):
    """Delete a user (Admin only)."""
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    if user.id == admin.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete your own account",
        )

    await db.delete(user)
    await db.commit()


@router.post("/{user_id}/make-admin", response_model=UserResponse)
async def make_admin(user_id: int, db: DBSession, admin: AdminUser):
    """Promote a user to admin (Admin only)."""
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    user.role = UserRole.ADMIN
    await db.commit()
    await db.refresh(user)
    return user
