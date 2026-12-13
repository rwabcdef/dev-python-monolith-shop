"""Shared fixtures for the API and Selenium tests.

These run against the *testing* stack (http://localhost:27403, database
shop_test_db), never the operational one.  Before the session the testing
database is rebuilt from db/init/sql so every run starts from the same
example data.  Set SHOP_TEST_RESET_DB=0 to skip the reset.
"""
import os
from pathlib import Path

import psycopg
import pytest
import requests

BASE_URL = os.getenv("SHOP_TEST_URL", "http://localhost:27403").rstrip("/")
KEYCLOAK_URL = os.getenv("SHOP_KEYCLOAK_URL", "http://localhost:27402/auth").rstrip("/")
TEST_DB_DSN = os.getenv("SHOP_TEST_DB_DSN", "postgresql://shop:shop@localhost:27432/shop_test_db")
SQL_DIR = Path(__file__).resolve().parent.parent / "db" / "init" / "sql"

USERS = {
    "admin": ("admin", "admin123"),
    "customer1": ("customer1", "customer123"),
    "customer2": ("customer2", "customer123"),
}


def reset_test_database() -> None:
    with psycopg.connect(TEST_DB_DSN, autocommit=True) as conn:
        if conn.execute("SELECT current_database()").fetchone()[0] != "shop_test_db":
            raise RuntimeError("Refusing to reset a database that is not shop_test_db")
        for name in ("schema.sql", "seed.sql"):
            conn.execute((SQL_DIR / name).read_text(encoding="utf-8"))


@pytest.fixture(scope="session", autouse=True)
def testing_stack():
    try:
        health = requests.get(f"{BASE_URL}/api/health", timeout=5).json()
    except requests.RequestException as exc:
        pytest.exit(f"Testing stack not reachable at {BASE_URL} ({exc}). Run: docker compose up -d", 2)
    if health.get("env") != "testing":
        pytest.exit(f"{BASE_URL} is not the testing app (env={health.get('env')}); refusing to run", 2)
    if os.getenv("SHOP_TEST_RESET_DB", "1") != "0":
        reset_test_database()


class ApiClient(requests.Session):
    """requests.Session that prefixes relative paths with base_url and sets a default timeout."""

    def __init__(self, base_url: str, token: str | None = None):
        super().__init__()
        self.base_url = base_url.rstrip("/")
        self.headers.update({"Accept": "application/json"})
        if token:
            self.headers["Authorization"] = f"Bearer {token}"

    def request(self, method, url, *args, **kwargs):
        if not url.startswith("http"):
            url = f"{self.base_url}/{url.lstrip('/')}"
        kwargs.setdefault("timeout", 5)
        return super().request(method, url, *args, **kwargs)


def get_token(user: str) -> str:
    username, password = USERS[user]
    r = requests.post(
        f"{KEYCLOAK_URL}/realms/shop/protocol/openid-connect/token",
        data={
            "grant_type": "password",
            "client_id": "shop-frontend",
            "username": username,
            "password": password,
            "scope": "openid",
        },
        timeout=10,
    )
    r.raise_for_status()
    return r.json()["access_token"]


@pytest.fixture(scope="session")
def base_url() -> str:
    return BASE_URL


@pytest.fixture(scope="session")
def tokens() -> dict[str, str]:
    return {user: get_token(user) for user in USERS}


@pytest.fixture(scope="session")
def api_client():
    """Factory: api_client(token=None) -> ApiClient for the testing stack's /api. Closed at session end."""
    clients: list[ApiClient] = []

    def make(token: str | None = None) -> ApiClient:
        client = ApiClient(f"{BASE_URL}/api", token=token)
        clients.append(client)
        return client

    yield make
    for client in clients:
        client.close()


@pytest.fixture(scope="session")
def api(api_client) -> ApiClient:
    """Anonymous client."""
    return api_client()


@pytest.fixture(scope="session")
def customer(api_client, tokens) -> ApiClient:
    return api_client(tokens["customer1"])


@pytest.fixture(scope="session")
def customer2(api_client, tokens) -> ApiClient:
    return api_client(tokens["customer2"])


@pytest.fixture(scope="session")
def admin(api_client, tokens) -> ApiClient:
    return api_client(tokens["admin"])
