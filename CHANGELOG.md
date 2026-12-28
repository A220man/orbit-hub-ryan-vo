# Changelog

## 1.13.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.12.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.11.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.10.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.9.1 — OIDC authentication

### Added
- **Keycloak OIDC integration** (docker-compose.yaml): keycloak service configured, issuer URL and client ID set in backend environment
- **Backend JWT validation** (auth_router.py, auth/manager.py): RS256 signature verification via Keycloak JWKS, audience/issuer validation, token expiration handling
- **Frontend login/logout flow** (AuthButton.tsx, App.tsx, api/client.ts): Keycloak OAuth authorization code flow with redirect to `/api/v1/auth/callback`, token storage in localStorage, authenticated API calls with Bearer token, Login/Hello User/Logout UI
- **Protected API endpoint** (/api/v1/me): Bearer token authentication via `get_current_user` dependency

### Changed
- Updated `frontend/src/api/client.ts`: Added `getAuthHeaders()` that reads token from localStorage and includes it as Bearer auth in all API calls
- Updated `frontend/src/App.tsx`: Added `AuthButton` component to header for login/logout state management
- Updated `PLAN.md`: Marked auth-oidc acceptance criteria as done
- Updated `STATUS.md`: documented completed items and no outstanding findings

### Fixed
- TypeScript type safety in frontend API client (proper handling of optional headers)

## 1.9.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.8.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.
