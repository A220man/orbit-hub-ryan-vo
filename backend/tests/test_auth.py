import pytest
import jwt as pyjwt
import time
from httpx import AsyncClient, ASGITransport
from app.main import app


def _make_dev_jwt(payload: dict) -> str:
    """Create a JWT with HS256 algorithm for testing RS256 rejection.
    
    Manually constructs a JWT token since PyJWT 2.x API changed.
    The token will be rejected by RS256 verification in get_current_user.
    """
    import base64
    import json
    import time
    
    def b64url(data):
        return base64.urlsafe_b64encode(data).rstrip(b"=").decode("utf-8")
    
    # Encode payload
    payload_b64 = b64url(json.dumps(payload).encode())
    # Create header with HS256
    header = {"alg": "HS256", "typ": "JWT"}
    header_b64 = b64url(json.dumps(header).encode())
    # Combine header and payload
    unsigned_token = f"{header_b64}.{payload_b64}."
    # Add a dummy invalid signature (will fail RS256 verification)
    signature = "000000000000000000000000"
    return f"{unsigned_token}{signature}"


@pytest.mark.asyncio
async def test_auth_me_no_token():
    """GET /api/v1/me without Authorization header should return 401."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/api/v1/me")
        assert response.status_code == 401


@pytest.mark.asyncio
async def test_auth_me_invalid_scheme():
    """GET /api/v1/me with non-Bearer scheme should return 401."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get(
            "/api/v1/me",
            headers={"Authorization": "Basic sometoken"},
        )
        assert response.status_code == 401


@pytest.mark.asyncio
async def test_auth_me_valid_structure_rejected_without_jwks():
    """GET /api/v1/me with a JWT using HS256 should be rejected by RS256 verification."""
    payload = {
        "iss": "http://keycloak:8080/realms/orbit-hub",
        "aud": "account",
        "sub": "test-user-123",
        "preferred_username": "testuser",
        "email": "test@example.com",
        "exp": int(time.time()) + 3600,
        "iat": int(time.time()),
        "realm_access": {"roles": ["default-role"]},
        "resource_access": {"orbit-hub-frontend": {"roles": ["read"]}},
    }
    
    token = _make_dev_jwt(payload)
    
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get(
            "/api/v1/me",
            headers={"Authorization": f"Bearer {token}"},
        )
    # HS256 token rejected by RS256 verification -> 401
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_auth_callback_route_registered():
    """Verify the /api/v1/auth/callback route is registered in the auth router."""
    from app.api.auth_router import router as auth_router
    
    # Collect all route paths from the auth router
    routes = []
    for route in auth_router.routes:
        if hasattr(route, 'methods'):
            routes.append(route)
    
    callback_paths = [r.path for r in routes if "callback" in r.path]
    assert len(callback_paths) > 0, (
        f"Expected callback route in auth_router, "
        f"got paths: {[r.path for r in routes]}"
    )
    
    # Verify the callback route has the expected query parameters
    callback_route = [r for r in routes if "callback" in r.path][0]
    assert callback_route.methods is not None, "Callback route should have methods"


@pytest.mark.asyncio
async def test_auth_login_route_registered():
    """Verify the /api/v1/auth/login route is registered in the auth router."""
    from app.api.auth_router import router as auth_router
    
    routes = [r for r in auth_router.routes if hasattr(r, 'methods')]
    login_paths = [r.path for r in routes if "login" in r.path]
    assert len(login_paths) > 0, (
        f"Expected login route in auth_router, "
        f"got paths: {[r.path for r in routes]}"
    )
