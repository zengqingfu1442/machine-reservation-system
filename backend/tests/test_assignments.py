import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Machine, Assignment, OSType, MachineStatus, SudoLevel
from tests.conftest import auth_header


@pytest.fixture
async def test_machine_for_assignment(db_session: AsyncSession) -> Machine:
    """Create a test machine for assignment tests."""
    machine = Machine(
        ip="192.168.2.100",
        hostname="assign-test-server",
        department="IT",
        os_type=OSType.LINUX,
        status=MachineStatus.ACTIVE,
    )
    db_session.add(machine)
    await db_session.commit()
    await db_session.refresh(machine)
    return machine


class TestAssignmentEndpoints:
    """Test assignment management endpoints."""

    @pytest.mark.asyncio
    async def test_create_assignment(
        self,
        client: AsyncClient,
        test_admin,
        admin_token,
        test_user,
        test_machine_for_assignment,
    ):
        """Test creating an assignment."""
        response = await client.post(
            "/api/v1/assignments/",
            headers=auth_header(admin_token),
            json={
                "user_id": test_user.id,
                "machine_id": test_machine_for_assignment.id,
                "sudo_level": "restricted",
                "restricted_commands": '["apt update", "apt install *"]',
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["user_id"] == test_user.id
        assert data["machine_id"] == test_machine_for_assignment.id
        assert data["sudo_level"] == "restricted"

    @pytest.mark.asyncio
    async def test_create_duplicate_assignment(
        self,
        client: AsyncClient,
        test_admin,
        admin_token,
        test_user,
        test_machine_for_assignment,
    ):
        """Test creating duplicate assignment."""
        # Create first assignment
        await client.post(
            "/api/v1/assignments/",
            headers=auth_header(admin_token),
            json={
                "user_id": test_user.id,
                "machine_id": test_machine_for_assignment.id,
            },
        )

        # Try to create duplicate
        response = await client.post(
            "/api/v1/assignments/",
            headers=auth_header(admin_token),
            json={
                "user_id": test_user.id,
                "machine_id": test_machine_for_assignment.id,
            },
        )
        assert response.status_code == 400
        assert "already exists" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_list_assignments(
        self,
        client: AsyncClient,
        test_admin,
        admin_token,
        test_user,
        test_machine_for_assignment,
    ):
        """Test listing assignments."""
        # Create an assignment
        await client.post(
            "/api/v1/assignments/",
            headers=auth_header(admin_token),
            json={
                "user_id": test_user.id,
                "machine_id": test_machine_for_assignment.id,
            },
        )

        response = await client.get(
            "/api/v1/assignments/",
            headers=auth_header(admin_token),
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1

    @pytest.mark.asyncio
    async def test_list_my_machines(
        self,
        client: AsyncClient,
        db_session,
        test_user,
        user_token,
        test_machine_for_assignment,
    ):
        """Test user listing their assigned machines."""
        # Create assignment directly in DB (avoid SSH calls)
        assignment = Assignment(
            user_id=test_user.id,
            machine_id=test_machine_for_assignment.id,
            sudo_level=SudoLevel.NONE,
            is_active=True,
        )
        db_session.add(assignment)
        await db_session.commit()

        response = await client.get(
            "/api/v1/assignments/my-machines",
            headers=auth_header(user_token),
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1

    @pytest.mark.asyncio
    async def test_update_assignment(
        self,
        client: AsyncClient,
        db_session,
        test_admin,
        admin_token,
        test_user,
        test_machine_for_assignment,
    ):
        """Test updating an assignment."""
        # Create assignment directly
        assignment = Assignment(
            user_id=test_user.id,
            machine_id=test_machine_for_assignment.id,
            sudo_level=SudoLevel.NONE,
        )
        db_session.add(assignment)
        await db_session.commit()
        await db_session.refresh(assignment)

        response = await client.patch(
            f"/api/v1/assignments/{assignment.id}",
            headers=auth_header(admin_token),
            json={"sudo_level": "full"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["sudo_level"] == "full"

    @pytest.mark.asyncio
    async def test_delete_assignment(
        self,
        client: AsyncClient,
        db_session,
        test_admin,
        admin_token,
        test_user,
        test_machine_for_assignment,
    ):
        """Test deleting an assignment."""
        # Create assignment directly
        assignment = Assignment(
            user_id=test_user.id,
            machine_id=test_machine_for_assignment.id,
        )
        db_session.add(assignment)
        await db_session.commit()
        await db_session.refresh(assignment)

        response = await client.delete(
            f"/api/v1/assignments/{assignment.id}",
            headers=auth_header(admin_token),
        )
        assert response.status_code == 204
