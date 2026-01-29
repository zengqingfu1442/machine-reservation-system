import io
from fastapi import APIRouter, HTTPException, status, UploadFile, File, BackgroundTasks
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from openpyxl import load_workbook

from app.api.deps import DBSession, AdminUser
from app.models import Machine, OSType, MachineStatus
from app.schemas import (
    MachineCreate,
    MachineUpdate,
    MachineResponse,
    MachineWithAssignments,
    BulkImportResult,
)
from app.services import ssh_service

router = APIRouter(prefix="/machines", tags=["Machines"])


@router.get("/", response_model=list[MachineResponse])
async def list_machines(
    db: DBSession,
    admin: AdminUser,
    skip: int = 0,
    limit: int = 100,
    department: str | None = None,
    status: MachineStatus | None = None,
):
    """List all machines (Admin only)."""
    query = select(Machine)

    if department:
        query = query.where(Machine.department == department)
    if status:
        query = query.where(Machine.status == status)

    query = query.offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


@router.post("/", response_model=MachineResponse, status_code=status.HTTP_201_CREATED)
async def create_machine(
    machine_data: MachineCreate,
    db: DBSession,
    admin: AdminUser,
    background_tasks: BackgroundTasks,
):
    """Create a new machine (Admin only)."""
    # Check if IP exists
    result = await db.execute(select(Machine).where(Machine.ip == machine_data.ip))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Machine with this IP already exists",
        )

    machine = Machine(**machine_data.model_dump())
    db.add(machine)
    await db.commit()
    await db.refresh(machine)

    # Test connection in background (use machine admin credentials if provided)
    background_tasks.add_task(
        test_machine_connection,
        machine.id,
        machine.ip,
        machine.ssh_port,
        machine.admin_username,
        machine.admin_password,
        machine.admin_private_key,
    )

    return machine


async def test_machine_connection(
    machine_id: int,
    ip: str,
    port: int,
    admin_username: str | None = None,
    admin_password: str | None = None,
    admin_private_key: str | None = None,
):
    """Background task to test machine connection using provided admin creds."""
    success, message = ssh_service.test_connection(ip, port, admin_username, admin_password, admin_private_key)
    # Log result (in production, update machine status)
    print(f"Machine {machine_id} ({ip}:{port}) connection test: {success} - {message}")


@router.get("/departments", response_model=list[str])
async def list_departments(db: DBSession, admin: AdminUser):
    """Get list of unique departments."""
    result = await db.execute(select(Machine.department).distinct())
    departments = result.scalars().all()
    return departments


@router.get("/{machine_id}", response_model=MachineWithAssignments)
async def get_machine(machine_id: int, db: DBSession, admin: AdminUser):
    """Get a specific machine (Admin only)."""
    result = await db.execute(
        select(Machine).options(selectinload(Machine.assignments)).where(Machine.id == machine_id)
    )
    machine = result.scalar_one_or_none()
    if not machine:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Machine not found")
    return machine


@router.patch("/{machine_id}", response_model=MachineResponse)
async def update_machine(
    machine_id: int,
    machine_data: MachineUpdate,
    db: DBSession,
    admin: AdminUser,
):
    """Update a machine (Admin only)."""
    result = await db.execute(select(Machine).where(Machine.id == machine_id))
    machine = result.scalar_one_or_none()
    if not machine:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Machine not found")

    update_data = machine_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(machine, field, value)

    await db.commit()
    await db.refresh(machine)
    return machine


@router.delete("/{machine_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_machine(machine_id: int, db: DBSession, admin: AdminUser):
    """Delete a machine (Admin only)."""
    result = await db.execute(select(Machine).where(Machine.id == machine_id))
    machine = result.scalar_one_or_none()
    if not machine:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Machine not found")

    await db.delete(machine)
    await db.commit()


@router.post("/{machine_id}/test-connection")
async def test_connection(machine_id: int, db: DBSession, admin: AdminUser):
    """Test SSH connection to a machine."""
    result = await db.execute(select(Machine).where(Machine.id == machine_id))
    machine = result.scalar_one_or_none()
    if not machine:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Machine not found")

    success, message = ssh_service.test_connection(
        machine.ip,
        machine.ssh_port,
        machine.admin_username,
        machine.admin_password,
        machine.admin_private_key,
    )

    return {"success": success, "message": message}


@router.post("/bulk-import", response_model=BulkImportResult)
async def bulk_import_machines(
    file: UploadFile = File(...),
    db: DBSession = None,
    admin: AdminUser = None,
):
    """
    Bulk import machines from Excel file.

    Expected columns: IP, Hostname, Subnet, Department, OS Type (linux/windows), SSH Port, Description
    """
    if not file.filename.endswith((".xlsx", ".xls")):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only Excel files (.xlsx, .xls) are supported",
        )

    content = await file.read()
    workbook = load_workbook(filename=io.BytesIO(content))
    sheet = workbook.active

    total = 0
    success = 0
    errors = []

    # Skip header row
    rows = list(sheet.iter_rows(min_row=2, values_only=True))

    for row_num, row in enumerate(rows, start=2):
        if not row or not row[0]:  # Skip empty rows
            continue

        total += 1
        try:
            ip = str(row[0]).strip()
            hostname = str(row[1]).strip() if row[1] else None
            subnet = str(row[2]).strip() if row[2] else None
            department = str(row[3]).strip() if row[3] else "Unknown"
            os_type_str = str(row[4]).strip().lower() if row[4] else "linux"
            ssh_port = int(row[5]) if row[5] else 22
            description = str(row[6]).strip() if len(row) > 6 and row[6] else None

            # Validate OS type
            os_type = OSType.LINUX if os_type_str == "linux" else OSType.WINDOWS

            # Check if machine exists
            result = await db.execute(select(Machine).where(Machine.ip == ip))
            if result.scalar_one_or_none():
                errors.append(f"Row {row_num}: Machine with IP {ip} already exists")
                continue

            machine = Machine(
                ip=ip,
                hostname=hostname,
                subnet=subnet,
                department=department,
                os_type=os_type,
                ssh_port=ssh_port,
                description=description,
            )
            db.add(machine)
            success += 1

        except Exception as e:
            errors.append(f"Row {row_num}: {str(e)}")

    if success > 0:
        await db.commit()

    return BulkImportResult(
        total=total,
        success=success,
        failed=total - success,
        errors=errors[:20],  # Limit errors to prevent huge responses
    )
