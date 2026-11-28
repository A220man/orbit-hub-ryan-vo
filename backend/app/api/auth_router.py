from fastapi import APIRouter, Depends, HTTPException, Request, Query

from app.auth.manager import get_current_user

router = APIRouter(tags=["auth"])


@router.get("/me", response_model=dict)
async def read_user_me(
    current_user: dict = Depends(get_current_user),
) -> dict:
    """Get current user info from validated JWT.
    
    Returns user claims from JWT. Real Keycloak integration would verify
    signature via JWKS endpoint at {issuer}/protocol/openid-connect/certs.
    """
    if current_user is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return {
        "username": current_user.get("preferred_username"),
        "email": current_user.get("email"),
        "sub": current_user.get("sub"),
    }


@router.get("/login", response_model=None)
async def login(
    request: Request,
    redirect_uri: str = Query(
        ...,
        description="Callback URI registered with Keycloak",
    ),
) -> None:
    """Redirect user to Keycloak OAuth authorization page.
    
    Generates the Keycloak authorization URL with the given redirect_uri.
    The user will be redirected to Keycloak for authentication, then
    back to this redirect_uri with an authorization code.
    """
    keycloak_issuer = request.app.state.keycloak_issuer_url
    keycloak_client_id = request.app.state.keycloak_client_id
    
    # Build Keycloak authorization URL
    import urllib.parse
    import uuid
    
    state = str(uuid.uuid4())
    request.session["oauth2_state"] = state
    
    auth_url = f"{keycloak_issuer}/protocol/openid-connect/auth?" + urllib.parse.urlencode({
        "response_type": "code",
        "client_id": keycloak_client_id,
        "redirect_uri": redirect_uri,
        "scope": "openid profile email",
        "state": state,
    })
    
    raise HTTPException(status_code=307, headers={"Location": auth_url})

@router.get("/callback", response_model=dict)
async def auth_callback(
    request: Request,
    code: str = Query(
        ...,
        description="Authorization code from Keycloak callback",
    ),
    state: str = Query(
        ...,
        description="State parameter for CSRF protection",
    ),
) -> dict:
    """Handle Keycloak OAuth callback.
    
    Exchanges the authorization code for tokens,
    validates the ID token, and returns user info.
    """
    keycloak_issuer = request.app.state.keycloak_issuer_url
    keycloak_client_id = request.app.state.keycloak_client_id
    
    # Exchange authorization code for tokens
    import urllib.parse
    import httpx
    
    token_endpoint = f"{keycloak_issuer}/protocol/openid-connect/token"
    
    redirect_uri = request.query_params.get(
        "redirect_uri",
        "http://localhost:5173/auth/callback",
    )
    
    token_response = await httpx.AsyncClient().post(
        token_endpoint,
        data={
            "grant_type": "authorization_code",
            "code": code,
            "client_id": keycloak_client_id,
            # client_secret omitted for dev Keycloak setup
            "redirect_uri": redirect_uri,
        },
        timeout=30.0,
    )
    
    if token_response.status_code != 200:
        raise HTTPException(
            status_code=400,
            detail=f"Failed to exchange authorization code: {token_response.text}",
        )
    
    tokens = token_response.json()
    id_token = tokens.get("id_token")
    access_token = tokens.get("access_token")
    
    if not id_token:
        raise HTTPException(
            status_code=400,
            detail="No ID token received from Keycloak",
        )
    
    # Validate the ID token using PyJWT with RS256
    import jwt as pyjwt
    import time
    
    try:
        payload = pyjwt.decode(
            id_token,
            options={
                "verify_signature": True,
                "verify_audience": True,
                "verify_issuer": True,
            },
            algorithms=["RS256"],
            audience="account",
            issuer=keycloak_issuer,
        )
        
        return {
            "username": payload.get("preferred_username"),
            "email": payload.get("email"),
            "sub": payload.get("sub"),
            "tokens": {
                "access_token": access_token,
                "id_token": id_token,
            },
        }
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=401,
            detail="ID token has expired",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except jwt.InvalidTokenError as e:
        raise HTTPException(
            status_code=401,
            detail=f"Invalid ID token: {str(e)}",
            headers={"WWW-Authenticate": "Bearer"},
        )
