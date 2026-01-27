import httpx
from urllib.parse import urlencode
from app.core.config import settings


class FeishuOAuthService:
    """Service for Feishu (Lark) OAuth2 authentication."""

    AUTH_URL = "https://open.feishu.cn/open-apis/authen/v1/authorize"
    TOKEN_URL = "https://open.feishu.cn/open-apis/authen/v1/oidc/access_token"
    USER_INFO_URL = "https://open.feishu.cn/open-apis/authen/v1/user_info"
    APP_TOKEN_URL = "https://open.feishu.cn/open-apis/auth/v3/app_access_token/internal"

    def __init__(self):
        self.app_id = settings.FEISHU_APP_ID
        self.app_secret = settings.FEISHU_APP_SECRET
        self.redirect_uri = settings.FEISHU_REDIRECT_URI

    def get_authorization_url(self, state: str | None = None) -> str:
        """Generate the Feishu OAuth authorization URL."""
        params = {
            "app_id": self.app_id,
            "redirect_uri": self.redirect_uri,
            "response_type": "code",
            "scope": "contact:user.base:readonly",
        }
        if state:
            params["state"] = state

        return f"{self.AUTH_URL}?{urlencode(params)}"

    async def _get_app_access_token(self) -> str:
        """Get app access token for API calls."""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                self.APP_TOKEN_URL,
                json={
                    "app_id": self.app_id,
                    "app_secret": self.app_secret,
                },
            )
            data = response.json()
            if data.get("code") != 0:
                raise ValueError(f"Failed to get app token: {data.get('msg')}")
            return data["app_access_token"]

    async def exchange_code_for_token(self, code: str) -> dict:
        """Exchange authorization code for access token."""
        app_token = await self._get_app_access_token()

        async with httpx.AsyncClient() as client:
            response = await client.post(
                self.TOKEN_URL,
                headers={"Authorization": f"Bearer {app_token}"},
                json={
                    "grant_type": "authorization_code",
                    "code": code,
                },
            )
            data = response.json()
            if data.get("code") != 0:
                raise ValueError(f"Failed to exchange code: {data.get('msg')}")
            return data["data"]

    async def get_user_info(self, access_token: str) -> dict:
        """Get user information using the access token."""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                self.USER_INFO_URL,
                headers={"Authorization": f"Bearer {access_token}"},
            )
            data = response.json()
            if data.get("code") != 0:
                raise ValueError(f"Failed to get user info: {data.get('msg')}")
            return data["data"]

    async def authenticate(self, code: str) -> dict:
        """Complete OAuth flow: exchange code and get user info."""
        token_data = await self.exchange_code_for_token(code)
        access_token = token_data["access_token"]
        user_info = await self.get_user_info(access_token)

        return {
            "feishu_id": user_info.get("open_id") or user_info.get("user_id"),
            "name": user_info.get("name"),
            "email": user_info.get("email"),
            "avatar_url": user_info.get("avatar_url"),
        }


# Singleton instance
feishu_service = FeishuOAuthService()
