# Auth & Sessions

**What it is.** Missing, weak, or client-side-only authentication and session handling: JWT/refresh tokens stored in `localStorage`, no expiry, session fixation, missing `httpOnly`/`Secure`/`SameSite` flags, password reset tokens that never expire, auth checks enforced only in the UI.

**How to spot it.**
- `localStorage.setItem('token'|'jwt'|'session'...)` in client code.
- Cookies set without `httpOnly`, `Secure`, `SameSite`.
- Auth state in React context/`useState` with no server verification; routes "protected" only by conditional rendering.
- JWTs decoded client-side with no signature/expiry check server-side.
- Middleware that checks only that *a* token exists, not that it is valid for *this* user/resource.

**Evidence to demand.**
- File:line of the client-side auth decision and of the server route it guards.
- A reproducible request: call the "protected" API without/with a forged token and show the response.
- Cookie flags as shown by `Set-Cookie` header or `document.cookie`.

**Fix pattern.** Server-side session verification on every protected route; `httpOnly; Secure; SameSite=Lax|Strict` cookies; short-lived access tokens + rotating refresh tokens; JWT `exp`/`iss`/`aud` verified server-side; move auth decisions out of the client.

**Default severity: High** (Critical when combined with data access, e.g. PII/payment data).
