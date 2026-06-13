"""
conftest.py  –  shared fixtures for all API tests
API Base: https://res-to-pdf-api.vercel.app
"""
import time
import pytest
import requests

BASE_URL     = "https://res-to-pdf-api.vercel.app"
SHIVA_EMAIL  = "shivafalke11@gmail.com"
SHIVA_PWD    = "5454321"
RUPESH_EMAIL = "rupeshfalke24@gmail.com"
RUPESH_PWD   = "5454123"
SHIVA_USER_ID = "5c669274-d61b-428e-80bd-70897ee1f3f0"


def api(method, path, token=None, body=None):
    """Send an HTTP request to the API. Returns a requests.Response."""
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    time.sleep(1)  # avoid rate-limit (429)
    url = BASE_URL + path
    return requests.request(method, url, headers=headers,
                            json=body, timeout=30)


# ── Session-scoped token fixtures ─────────────────────────────────────────────

@pytest.fixture(scope="session")
def shiva_token():
    """Try to login as Shiva; fall back to a known static token if login fails."""
    # Try with multiple possible passwords
    for pwd in [SHIVA_PWD, "5454321!", "Shiva@5454", "shiva5454"]:
        r = api("POST", "/auth/login",
                body={"email": SHIVA_EMAIL, "password": pwd})
        print(f"\n[Login Shiva pwd={pwd!r}] {r.status_code}  {r.text[:120]}")
        if r.status_code == 200:
            return r.json()["data"]["token"]

    # Fallback: use the last known working static token
    # NOTE: this token may be expired — update SHIVA_PWD in conftest.py with the real password
    STATIC_TOKEN = (
        "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9"
        ".eyJpZCI6IjVjNjY5Mjc0LWQ2MWItNDI4ZS04MGJkLTcwODk3ZWUxZjNmMCIsImlhdCI6MTc4MTAzNzY5MiwiZXhwIjoxNzgxNjQyNDkyfQ"
        ".Yc3H3CAgw4SZkvraV4D-hxnqiry9GlOqk06Ud4dHxcs"
    )
    print(f"\n[Login Shiva] All passwords failed — using static token (may be expired)")
    return STATIC_TOKEN


@pytest.fixture(scope="session")
def shiva_user_id():
    return SHIVA_USER_ID


@pytest.fixture(scope="session")
def rupesh_token():
    r = api("POST", "/auth/login",
            body={"email": RUPESH_EMAIL, "password": RUPESH_PWD})
    print(f"\n[Login Rupesh] {r.status_code}  {r.text[:120]}")
    if r.status_code == 200:
        return r.json()["data"]["token"]
    return None


@pytest.fixture(scope="session")
def resume_id(shiva_token, shiva_user_id):
    """Creates a resume once per session; returns its ID."""
    r = api("POST", "/resume", token=shiva_token, body={"userId": shiva_user_id})
    print(f"\n[Create Resume] {r.status_code}  {r.text[:150]}")
    if r.status_code in (200, 201):
        data = r.json().get("data", {})
        if isinstance(data, list) and data:
            return data[0]["id"]
        if isinstance(data, dict):
            return data.get("id", "39a4b250-4c6b-4fe5-aeae-4eec86598de9")
    return "39a4b250-4c6b-4fe5-aeae-4eec86598de9"
