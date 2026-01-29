from fastapi import APIRouter, HTTPException, status, BackgroundTasks
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.api.deps import DBSession, CurrentUser, AdminUser
from app.models import Assignment, Machine, User, PublicKey
from app.schemas import (
    AssignmentCreate,
    AssignmentUpdate,
    AssignmentResponse,
    AssignmentWithDetails,
)
from app.services import ssh_service

router = APIRouter(prefix="/assignments", tags=["Assignments"])


@router.get("/", response_model=list[AssignmentWithDetails])
async def list_assignments(
    db: DBSession,
    admin: AdminUser,
    user_id: int | None = None,
    machine_id: int | None = None,
):
    """List all assignments (Admin only)."""
    query = select(Assignment).options(
        selectinload(Assignment.user),
        selectinload(Assignment.machine),
    )

    if user_id:
        query = query.where(Assignment.user_id == user_id)
    if machine_id:
        query = query.where(Assignment.machine_id == machine_id)

    result = await db.execute(query)
    return result.scalars().all()


@router.get("/my-machines", response_model=list[AssignmentWithDetails])
async def list_my_machines(db: DBSession, current_user: CurrentUser):
    """List machines assigned to current user."""
    result = await db.execute(
        select(Assignment)
        .options(selectinload(Assignment.machine))
        .where(Assignment.user_id == current_user.id, Assignment.is_active == True)
    )
    assignments = result.scalars().all()
    return assignments


@router.post("/", response_model=AssignmentResponse, status_code=status.HTTP_201_CREATED)
async def create_assignment(
    assignment_data: AssignmentCreate,
    db: DBSession,
    admin: AdminUser,
    background_tasks: BackgroundTasks,
):
    """Create a new assignment (Admin only)."""
    # Verify user exists
    result = await db.execute(select(User).where(User.id == assignment_data.user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    # Verify machine exists
    result = await db.execute(select(Machine).where(Machine.id == assignment_data.machine_id))
    machine = result.scalar_one_or_none()
    if not machine:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Machine not found")

    # Check for existing assignment
    result = await db.execute(
        select(Assignment).where(
            Assignment.user_id == assignment_data.user_id,
            Assignment.machine_id == assignment_data.machine_id,
        )
    )
    existing = result.scalar_one_or_none()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Assignment already exists",
        )

    assignment = Assignment(**assignment_data.model_dump())
    db.add(assignment)
    await db.commit()
    await db.refresh(assignment)

    # Get user's public keys
    result = await db.execute(select(PublicKey).where(PublicKey.user_id == user.id))
    public_keys = result.scalars().all()

    # Execute remote SSH setup in background
    background_tasks.add_task(
        setup_remote_access,
        user.username,
        machine.ip,
        machine.ssh_port,
        machine.os_type.value,
        [pk.key_content for pk in public_keys],
        assignment.sudo_level,
        assignment.restricted_commands,
        machine.admin_username,
        machine.admin_password,
        machine.admin_private_key,
    )

    return assignment


async def setup_remote_access(
    username: str,
    ip: str,
    port: int,
    os_type: str,
    public_keys: list[str],
    sudo_level,
    restricted_commands: str | None,
    admin_username: str | None = None,
    admin_password: str | None = None,
    admin_private_key: str | None = None,
):
    """Background task to set up remote SSH access."""
    # Create user
    success, message = ssh_service.create_user(
        ip, port, username, os_type, admin_username, admin_password, admin_private_key
    )
    if not success:
        print(f"Failed to create user {username} on {ip}: {message}")
        return

    # Add public keys
    for key in public_keys:
        success, message = ssh_service.add_public_key(
            ip, port, username, key, os_type, admin_username, admin_password, admin_private_key
        )
        if not success:
            print(f"Failed to add public key for {username} on {ip}: {message}")

    # Configure sudo
    if os_type == "linux":
        success, message = ssh_service.configure_sudo(
            ip, port, username, sudo_level, restricted_commands, admin_username, admin_password, admin_private_key
        )
        if not success:
            print(f"Failed to configure sudo for {username} on {ip}: {message}")

    print(f"Remote access setup completed for {username} on {ip}")


@router.get("/{assignment_id}", response_model=AssignmentWithDetails)
async def get_assignment(assignment_id: int, db: DBSession, admin: AdminUser):
    """Get a specific assignment (Admin only)."""
    result = await db.execute(
        select(Assignment)
        .options(selectinload(Assignment.user), selectinload(Assignment.machine))
        .where(Assignment.id == assignment_id)
    )
    assignment = result.scalar_one_or_none()
    if not assignment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assignment not found")
    return assignment


@router.patch("/{assignment_id}", response_model=AssignmentResponse)
async def update_assignment(
    assignment_id: int,
    assignment_data: AssignmentUpdate,
    db: DBSession,
    admin: AdminUser,
    background_tasks: BackgroundTasks,
):
    """Update an assignment (Admin only)."""
    result = await db.execute(
        select(Assignment)
        .options(selectinload(Assignment.user), selectinload(Assignment.machine))
        .where(Assignment.id == assignment_id)
    )
    assignment = result.scalar_one_or_none()
    if not assignment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assignment not found")

    update_data = assignment_data.model_dump(exclude_unset=True)

    # Check if sudo settings changed
    sudo_changed = "sudo_level" in update_data or "restricted_commands" in update_data

    for field, value in update_data.items():
        setattr(assignment, field, value)

    await db.commit()
    await db.refresh(assignment)

    # Update remote sudo config if changed
    if sudo_changed and assignment.machine.os_type.value == "linux":
        background_tasks.add_task(
            ssh_service.configure_sudo,
            assignment.machine.ip,
            assignment.machine.ssh_port,
            assignment.user.username,
            assignment.sudo_level,
            assignment.restricted_commands,
        )

    return assignment


@router.delete("/{assignment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_assignment(
    assignment_id: int,
    db: DBSession,
    admin: AdminUser,
    background_tasks: BackgroundTasks,
):
    """Delete an assignment and revoke access (Admin only)."""
    result = await db.execute(
        select(Assignment)
        .options(selectinload(Assignment.user), selectinload(Assignment.machine))
        .where(Assignment.id == assignment_id)
    )
    assignment = result.scalar_one_or_none()
    if not assignment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assignment not found")

    # Revoke remote access in background
    background_tasks.add_task(
        ssh_service.remove_user_access,
        assignment.machine.ip,
        assignment.machine.ssh_port,
        assignment.user.username,
        assignment.machine.os_type.value,
        assignment.machine.admin_username,
        assignment.machine.admin_password,
        assignment.machine.admin_private_key,
    )

    await db.delete(assignment)
    await db.commit()
