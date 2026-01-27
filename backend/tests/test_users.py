import pytest
from httpx import AsyncClient

from tests.conftest import auth_header


class TestUserEndpoints:
    """Test user management endpoints."""

    @pytest.mark.asyncio
    async def test_list_users_as_admin(self, client: AsyncClient, test_admin, admin_token):
        """Test listing users as admin."""
        response = await client.get(
            "/api/v1/users/",
            headers=auth_header(admin_token),
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1

    @pytest.mark.asyncio
    async def test_list_users_as_regular_user(self, client: AsyncClient, test_user, user_token):
        """Test listing users as regular user (should fail)."""
        response = await client.get(
            "/api/v1/users/",
            headers=auth_header(user_token),
        )
        assert response.status_code == 403

    @pytest.mark.asyncio
    async def test_get_my_profile(self, client: AsyncClient, test_user, user_token):
        """Test getting own profile."""
        response = await client.get(
            "/api/v1/users/me",
            headers=auth_header(user_token),
        )
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "testuser"

    @pytest.mark.asyncio
    async def test_get_user_by_id(self, client: AsyncClient, test_user, test_admin, admin_token):
        """Test getting user by ID as admin."""
        response = await client.get(
            f"/api/v1/users/{test_user.id}",
            headers=auth_header(admin_token),
        )
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "testuser"

    @pytest.mark.asyncio
    async def test_update_user(self, client: AsyncClient, test_user, test_admin, admin_token):
        """Test updating user as admin."""
        response = await client.patch(
            f"/api/v1/users/{test_user.id}",
            headers=auth_header(admin_token),
            json={"email": "updated@example.com"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == "updated@example.com"

    @pytest.mark.asyncio
    async def test_delete_user(self, client: AsyncClient, test_user, test_admin, admin_token):
        """Test deleting user as admin."""
        response = await client.delete(
            f"/api/v1/users/{test_user.id}",
            headers=auth_header(admin_token),
        )
        assert response.status_code == 204

    @pytest.mark.asyncio
    async def test_cannot_delete_self(self, client: AsyncClient, test_admin, admin_token):
        """Test admin cannot delete themselves."""
        response = await client.delete(
            f"/api/v1/users/{test_admin.id}",
            headers=auth_header(admin_token),
        )
        assert response.status_code == 400

    @pytest.mark.asyncio
    async def test_make_admin(self, client: AsyncClient, test_user, test_admin, admin_token):
        """Test promoting user to admin."""
        response = await client.post(
            f"/api/v1/users/{test_user.id}/make-admin",
            headers=auth_header(admin_token),
        )
        assert response.status_code == 200
        data = response.json()
        assert data["role"] == "admin"
