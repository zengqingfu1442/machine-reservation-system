import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Machine, OSType, MachineStatus
from tests.conftest import auth_header


@pytest.fixture
async def test_machine(db_session: AsyncSession) -> Machine:
    """Create a test machine."""
    machine = Machine(
        ip="192.168.1.100",
        hostname="test-server",
        subnet="192.168.1.0/24",
        department="IT",
        os_type=OSType.LINUX,
        status=MachineStatus.ACTIVE,
        ssh_port=22,
    )
    db_session.add(machine)
    await db_session.commit()
    await db_session.refresh(machine)
    return machine


class TestMachineEndpoints:
    """Test machine management endpoints."""

    @pytest.mark.asyncio
    async def test_list_machines(self, client: AsyncClient, test_admin, admin_token, test_machine):
        """Test listing machines as admin."""
        response = await client.get(
            "/api/v1/machines/",
            headers=auth_header(admin_token),
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1

    @pytest.mark.asyncio
    async def test_list_machines_unauthorized(self, client: AsyncClient, test_user, user_token):
        """Test listing machines as regular user (should fail)."""
        response = await client.get(
            "/api/v1/machines/",
            headers=auth_header(user_token),
        )
        assert response.status_code == 403

    @pytest.mark.asyncio
    async def test_create_machine(self, client: AsyncClient, test_admin, admin_token):
        """Test creating a machine."""
        response = await client.post(
            "/api/v1/machines/",
            headers=auth_header(admin_token),
            json={
                "ip": "10.0.0.1",
                "hostname": "new-server",
                "department": "R&D",
                "os_type": "linux",
                "ssh_port": 22,
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["ip"] == "10.0.0.1"
        assert data["department"] == "R&D"

    @pytest.mark.asyncio
    async def test_create_duplicate_ip(
        self, client: AsyncClient, test_admin, admin_token, test_machine
    ):
        """Test creating machine with duplicate IP."""
        response = await client.post(
            "/api/v1/machines/",
            headers=auth_header(admin_token),
            json={
                "ip": "192.168.1.100",
                "department": "IT",
            },
        )
        assert response.status_code == 400
        assert "already exists" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_get_machine(
        self, client: AsyncClient, test_admin, admin_token, test_machine
    ):
        """Test getting a machine by ID."""
        response = await client.get(
            f"/api/v1/machines/{test_machine.id}",
            headers=auth_header(admin_token),
        )
        assert response.status_code == 200
        data = response.json()
        assert data["ip"] == "192.168.1.100"

    @pytest.mark.asyncio
    async def test_update_machine(
        self, client: AsyncClient, test_admin, admin_token, test_machine
    ):
        """Test updating a machine."""
        response = await client.patch(
            f"/api/v1/machines/{test_machine.id}",
            headers=auth_header(admin_token),
            json={"hostname": "updated-server", "status": "maintenance"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["hostname"] == "updated-server"
        assert data["status"] == "maintenance"

    @pytest.mark.asyncio
    async def test_delete_machine(
        self, client: AsyncClient, test_admin, admin_token, test_machine
    ):
        """Test deleting a machine."""
        response = await client.delete(
            f"/api/v1/machines/{test_machine.id}",
            headers=auth_header(admin_token),
        )
        assert response.status_code == 204

    @pytest.mark.asyncio
    async def test_list_departments(
        self, client: AsyncClient, test_admin, admin_token, test_machine
    ):
        """Test listing departments."""
        response = await client.get(
            "/api/v1/machines/departments",
            headers=auth_header(admin_token),
        )
        assert response.status_code == 200
        data = response.json()
        assert "IT" in data

    @pytest.mark.asyncio
    async def test_filter_by_department(
        self, client: AsyncClient, test_admin, admin_token, test_machine
    ):
        """Test filtering machines by department."""
        response = await client.get(
            "/api/v1/machines/?department=IT",
            headers=auth_header(admin_token),
        )
        assert response.status_code == 200
        data = response.json()
        assert all(m["department"] == "IT" for m in data)
