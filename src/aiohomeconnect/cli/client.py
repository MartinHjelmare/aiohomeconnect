"""Provide a CLI client for Home Connect API."""

from __future__ import annotations

import asyncio
from enum import StrEnum
import hmac
import json
from pathlib import Path
import time
from typing import TYPE_CHECKING, Any, Self

from authlib.integrations.httpx_client import AsyncOAuth2Client, OAuthError
from httpx import AsyncClient, HTTPError

from aiohomeconnect.client import AbstractAuth, Client
from aiohomeconnect.const import (
    API_ENDPOINT,
    API_ENDPOINT_CHINA,
    OAUTH2_AUTHORIZE,
    OAUTH2_AUTHORIZE_CHINA,
    OAUTH2_TOKEN,
    OAUTH2_TOKEN_CHINA,
)
from aiohomeconnect.model.error import HomeConnectError

try:
    # authlib uses httpx2 instead of httpx when httpx2 is installed.
    from httpx2 import HTTPError as OAuthHTTPError  # ty: ignore[import-not-found]
except ImportError:
    OAuthHTTPError = HTTPError

if TYPE_CHECKING:
    from types import TracebackType

TOKEN_FILE = "token.json"  # noqa: S105
TOKEN_EXPIRES_MARGIN = 20


class TokenError(HomeConnectError):
    """Raised when the CLI has no valid access token."""


class Server(StrEnum):
    """Represent the server."""

    GLOBAL = "global"
    CN = "cn"


class CLIClient(Client):
    """Represent a CLI client for Home Connect API."""

    def __init__(
        self,
        client_id: str,
        client_secret: str,
        redirect_uri: str | None = None,
        scope: str | None = None,
        server: Server = Server.GLOBAL,
    ) -> None:
        """Initialize the client."""
        host = API_ENDPOINT_CHINA if server == Server.CN else API_ENDPOINT
        self._httpx_client = AsyncClient()
        self._token_manager = TokenManager(
            client_id=client_id,
            client_secret=client_secret,
            redirect_uri=redirect_uri,
            scope=scope,
            server=server,
        )
        super().__init__(Auth(self._httpx_client, host, self._token_manager))

    async def __aenter__(self) -> Self:
        """Return the client."""
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Close the HTTP clients."""
        try:
            await self._httpx_client.aclose()
        finally:
            await self._token_manager.close()


class Auth(AbstractAuth):
    """Implement the authentication."""

    def __init__(
        self,
        httpx_client: AsyncClient,
        host: str,
        token_manager: TokenManager,
    ) -> None:
        """Initialize the auth."""
        super().__init__(httpx_client, host)
        self.token_manager = token_manager

    async def async_get_access_token(self) -> str:
        """Return a valid access token."""
        if self.token_manager.access_token is None:
            await self.token_manager.load_access_token()
        if self.token_manager.access_token is None:
            raise TokenError(
                f"No access token in {TOKEN_FILE}, run the authorize command first"
            )
        if self.token_manager.is_token_valid():
            return self.token_manager.access_token

        try:
            await self.token_manager.refresh_access_token()
        except OAuthError as e:
            hint = (
                ", run the authorize command again"
                if e.error == "invalid_grant"
                else ""
            )
            raise TokenError(
                f"Token refresh failed: {type(e).__name__}: {e}{hint}"
            ) from e
        except (
            HTTPError,
            OAuthHTTPError,
            ValueError,
            LookupError,
            TypeError,
        ) as e:
            raise TokenError(f"Token refresh failed: {type(e).__name__}: {e}") from e
        await self.token_manager.save_access_token()

        return self.token_manager.access_token


class TokenManager:
    """Manage the tokens for authentication."""

    def __init__(
        self,
        client_id: str,
        client_secret: str,
        redirect_uri: str | None = None,
        scope: str | None = None,
        server: Server = Server.GLOBAL,
    ) -> None:
        """Initialize the token manager."""
        self.access_token: str | None = None
        self._refresh_token: str | None = None
        self._state: str | None = None
        self._token: dict[str, Any] = {}
        match server:
            case Server.GLOBAL:
                self._token_url = OAUTH2_TOKEN
                self._authorization_url = OAUTH2_AUTHORIZE
            case Server.CN:
                self._token_url = OAUTH2_TOKEN_CHINA
                self._authorization_url = OAUTH2_AUTHORIZE_CHINA
        self._client = AsyncOAuth2Client(
            client_id,
            client_secret,
            scope=scope,
            redirect_uri=redirect_uri,
        )

    async def close(self) -> None:
        """Close the OAuth client."""
        await self._client.aclose()

    async def create_authorization_url(self) -> str:
        """Create the authorization URL."""
        uri, self._state = self._client.create_authorization_url(
            self._authorization_url,
        )
        return uri

    def is_state_valid(self, state: str) -> bool:
        """Check if the state is the one of the authorization URL."""
        return self._state is not None and hmac.compare_digest(
            state.encode(), self._state.encode()
        )

    def is_token_valid(self) -> bool:
        """Check if the token is valid."""
        return self._token["expires_at"] > time.time() + TOKEN_EXPIRES_MARGIN

    async def fetch_access_token(self, code: str) -> None:
        """Fetch the access token."""
        token = self._token = await self._client.fetch_token(
            self._token_url,
            code=code,
            grant_type="authorization_code",
            state=self._state,
        )
        self._validate_token()
        self.access_token = token["access_token"]
        await self.save_access_token()

    async def load_access_token(self) -> None:
        """Load the access token."""
        await asyncio.to_thread(self._load_access_token)
        self.access_token = self._token.get("access_token")
        self._refresh_token = self._token.get("refresh_token")

    async def refresh_access_token(self) -> None:
        """Refresh the access token."""
        if self._refresh_token is None:
            raise TokenError(
                f"No refresh token in {TOKEN_FILE}, run the authorize command again"
            )
        token = self._token = await self._client.refresh_token(
            self._token_url,
            refresh_token=self._refresh_token,
            client_id=self._client.client_id,
            client_secret=self._client.client_secret,
        )
        self._validate_token()
        self.access_token = token["access_token"]
        self._refresh_token = token["refresh_token"]

    async def save_access_token(self) -> None:
        """Save the access token."""
        await asyncio.to_thread(self._save_access_token)

    def _load_access_token(self) -> None:
        """Load the access token."""
        try:
            token = json.loads(Path(TOKEN_FILE).read_text(encoding="utf-8"))
        except FileNotFoundError:
            return
        except ValueError as e:
            raise TokenError(
                f"{TOKEN_FILE} is not valid JSON, run the authorize command again"
            ) from e
        if not isinstance(token, dict):
            raise TokenError(
                f"{TOKEN_FILE} is not a JSON object, run the authorize command again"
            )
        if token.get("access_token") is not None and not isinstance(
            token.get("expires_at"), int | float
        ):
            raise TokenError(
                f"No valid expires_at in {TOKEN_FILE}, run the authorize command again"
            )
        self._token = token

    def _save_access_token(self) -> None:
        """Save the access token."""
        Path(TOKEN_FILE).write_text(json.dumps(self._token, indent=2), encoding="utf-8")

    def _validate_token(self) -> None:
        """Validate the token."""
        token = self._token
        token["expires_in"] = int(token["expires_in"])
        token["expires_at"] = time.time() + token["expires_in"]
