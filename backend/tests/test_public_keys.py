import pytest
from httpx import AsyncClient

from tests.conftest import auth_header


class TestPublicKeyEndpoints:
    """Test public key management endpoints."""

    VALID_SSH_KEY = "ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAABgQC7example test@example.com"

    @pytest.mark.asyncio
    async def test_add_public_key(self, client: AsyncClient, test_user, user_token):
        """Test adding a public key."""
        response = await client.post(
            "/api/v1/public-keys/",
            headers=auth_header(user_token),
            json={
                "name": "My Laptop Key",
                "key_content": self.VALID_SSH_KEY,
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "My Laptop Key"
        assert "fingerprint" in data

    @pytest.mark.asyncio
    async def test_add_invalid_key(self, client: AsyncClient, test_user, user_token):
        """Test adding an invalid public key."""
        response = await client.post(
            "/api/v1/public-keys/",
            headers=auth_header(user_token),
            json={
                "name": "Invalid Key",
                "key_content": "not-a-valid-ssh-key",
            },
        )
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_list_public_keys(self, client: AsyncClient, test_user, user_token):
        """Test listing public keys."""
        # First add a key
        await client.post(
            "/api/v1/public-keys/",
            headers=auth_header(user_token),
            json={
                "name": "Test Key",
                "key_content": self.VALID_SSH_KEY,
            },
        )

        response = await client.get(
            "/api/v1/public-keys/",
            headers=auth_header(user_token),
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1

    @pytest.mark.asyncio
    async def test_delete_public_key(self, client: AsyncClient, test_user, user_token):
        """Test deleting a public key."""
        # First add a key
        add_response = await client.post(
            "/api/v1/public-keys/",
            headers=auth_header(user_token),
            json={
                "name": "To Delete",
                "key_content": self.VALID_SSH_KEY,
            },
        )
        key_id = add_response.json()["id"]

        # Delete the key
        response = await client.delete(
            f"/api/v1/public-keys/{key_id}",
            headers=auth_header(user_token),
        )
        assert response.status_code == 204

    @pytest.mark.asyncio
    async def test_add_duplicate_key(self, client: AsyncClient, test_user, user_token):
        """Test adding duplicate key."""
        # Add first key
        await client.post(
            "/api/v1/public-keys/",
            headers=auth_header(user_token),
            json={
                "name": "First Key",
                "key_content": self.VALID_SSH_KEY,
            },
        )

        # Try to add same key again
        response = await client.post(
            "/api/v1/public-keys/",
            headers=auth_header(user_token),
            json={
                "name": "Second Key",
                "key_content": self.VALID_SSH_KEY,
            },
        )
        assert response.status_code == 400
        assert "already exists" in response.json()["detail"]
